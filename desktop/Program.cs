using System.Diagnostics;
using System.Reflection;
using System.Text.Json;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace WuhanCampus;

static class Program
{
    [STAThread]
    static int Main(string[] args)
    {
        ApplicationConfiguration.Initialize();
        using var campus = new CampusWindow(args.Contains("--verify"), args.Contains("--gates"));
        Application.Run(campus);
        return campus.ExitStatus;
    }
}

// Only the packaged resources can be read. No port, file server or connection
// to the public website is involved. The shared renderer still sees a secure
// document origin, including for fetch, modules and local view preferences.
sealed partial class CampusWindow : Form
{
    const string Origin = "https://campus.invalid";
    const string Caption = "武汉大学 · 珞珈山三维校园";
    readonly WebView2 web = new() { Dock = DockStyle.Fill, DefaultBackgroundColor = Color.FromArgb(18, 47, 44) };
    readonly bool verify;
    readonly Assembly assembly = typeof(Program).Assembly;
    readonly Dictionary<string, string> files = new(StringComparer.Ordinal);
    readonly List<string> missing = new();
    readonly List<string> requests = new();
    readonly Stopwatch launch = Stopwatch.StartNew();
    readonly string evidence = Path.GetFullPath("output/desktop/verification");
    CoreWebView2 core = null!;
    FormWindowState previousState;
    Rectangle previousBounds;
    bool full;
    public int ExitStatus { get; private set; }

    public CampusWindow(bool verify, bool gates)
    {
        this.verify = verify;
        Text = Caption;
        Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        BackColor = web.DefaultBackgroundColor;
        MinimumSize = new Size(780, 540);
        ClientSize = new Size(1440, 900);
        StartPosition = FormStartPosition.CenterScreen;
        if (verify)
        {
            Directory.CreateDirectory(evidence);
            ShowInTaskbar = false;
            Opacity = 0;
        }
        else WindowState = FormWindowState.Maximized;
        Controls.Add(web);
        Shown += async (_, _) =>
        {
            try
            {
                await StartCampus();
                if (verify && gates) await VerifyGates();
                else if (verify) await Verify();
            }
            catch (Exception error)
            {
                ExitStatus = 1;
                if (verify) File.WriteAllText(Path.Combine(evidence, "error.txt"), error.ToString());
                else MessageBox.Show(this, "本地校园未能启动。请检查 Microsoft Edge WebView2 运行时与磁盘空间。\n\n" +
                    error.Message, Caption, MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally { if (verify || ExitStatus != 0) Close(); }
        };
    }

    async Task StartCampus()
    {
        foreach (var id in assembly.GetManifestResourceNames())
        {
            var name = id.Replace('\\', '/');
            if (name.StartsWith("site/", StringComparison.Ordinal)) files.Add(name[4..], id);
        }
        if (!files.ContainsKey("/index.html") || !files.ContainsKey("/campus.glb"))
            throw new InvalidOperationException("未找到内嵌的校园资源。");
        var profile = verify ? Path.Combine(evidence, "profile") : Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "WuhanCampus", "WebView2");
        var args = "--disable-background-networking";
        if (verify) args += " --disable-background-timer-throttling --disable-renderer-backgrounding --disable-backgrounding-occluded-windows";
        var environment = await CoreWebView2Environment.CreateAsync(null, profile, new CoreWebView2EnvironmentOptions(args));
        await web.EnsureCoreWebView2Async(environment);
        core = web.CoreWebView2;
        core.Settings.AreDefaultContextMenusEnabled = false;
        core.Settings.AreDevToolsEnabled = false;
        core.Settings.AreBrowserAcceleratorKeysEnabled = false;
        core.Settings.IsStatusBarEnabled = false;
        core.Settings.IsZoomControlEnabled = false;
        core.Settings.IsSwipeNavigationEnabled = false;
        core.Settings.IsBuiltInErrorPageEnabled = false;
        core.Settings.IsGeneralAutofillEnabled = false;
        core.Settings.IsPasswordAutosaveEnabled = false;
        core.NavigationStarting += (_, e) => e.Cancel = !Local(e.Uri);
        core.NewWindowRequested += (_, e) => e.Handled = true;
        core.PermissionRequested += (_, e) => e.State = CoreWebView2PermissionState.Deny;
        core.AddWebResourceRequestedFilter("*", CoreWebView2WebResourceContext.All);
        core.WebResourceRequested += Serve;
        core.WebMessageReceived += OnMessage;
        core.DownloadStarting += SavePicture;
        core.ContainsFullScreenElementChanged += (_, _) => Fullscreen(core.ContainsFullScreenElement);
        await core.AddScriptToExecuteOnDocumentCreatedAsync(
            "Object.defineProperty(window,'__WHU_LOCAL__',{value:true})");
        if (verify) await core.AddScriptToExecuteOnDocumentCreatedAsync(
            "Object.defineProperty(window,'__WHU_VERIFY__',{value:true})");
        core.Navigate(Origin + "/index.html" + (verify ? "?quality=full" : ""));
        web.Focus();
    }

    static bool Local(string address) => Uri.TryCreate(address, UriKind.Absolute, out var uri)
        && uri.GetLeftPart(UriPartial.Authority) == Origin;

    void Serve(object? _, CoreWebView2WebResourceRequestedEventArgs e)
    {
        var address = e.Request.Uri;
        if (address.StartsWith("blob:" + Origin + "/") || address.StartsWith("data:")) return;
        var path = Local(address) ? Uri.UnescapeDataString(new Uri(address).AbsolutePath) : "";
        if (path == "/") path = "/index.html";
        if (!files.TryGetValue(path, out var id))
        {
            if (verify && path != "/favicon.ico") missing.Add(path.Length > 0 ? path : "external");
            e.Response = core.Environment.CreateWebResourceResponse(null, 404, "Unavailable", "");
            return;
        }
        if (verify) requests.Add(path);
        var mime = Path.GetExtension(path) switch
        {
            ".js" => "text/javascript; charset=utf-8",
            ".html" => "text/html; charset=utf-8",
            ".css" => "text/css; charset=utf-8",
            ".svg" => "image/svg+xml",
            ".webp" => "image/webp",
            ".png" => "image/png",
            ".glb" => "model/gltf-binary",
            ".json" => "application/json",
            ".txt" => "text/plain; charset=utf-8",
            _ => "application/octet-stream"
        };
        var stream = assembly.GetManifestResourceStream(id)!;
        var headers = $"Content-Type: {mime}\r\nContent-Length: {stream.Length}\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff";
        e.Response = core.Environment.CreateWebResourceResponse(stream, 200, "OK", headers);
    }

    void Fullscreen(bool on)
    {
        if (full == on) return;
        full = on;
        if (on)
        {
            previousState = WindowState;
            previousBounds = WindowState == FormWindowState.Normal ? Bounds : RestoreBounds;
            var bounds = Screen.FromControl(this).Bounds;
            WindowState = FormWindowState.Normal;
            FormBorderStyle = FormBorderStyle.None;
            Bounds = bounds;
        }
        else
        {
            FormBorderStyle = FormBorderStyle.Sizable;
            Bounds = previousBounds;
            WindowState = previousState;
        }
    }

    void OnMessage(object? _, CoreWebView2WebMessageReceivedEventArgs eventArgs)
    {
        if (!Local(eventArgs.Source)) return;
        var message = eventArgs.TryGetWebMessageAsString();
        if (message == "fullscreen") Fullscreen(!full);
        if (message == "escape" && full) Fullscreen(false);
        if (message == "ready" && !verify) Text = Caption + "    ·    本地漫游";
        if (message.StartsWith("copy:") && message.Length < 650 && !verify)
        {
            try
            {
                Clipboard.SetText(message[5..]);
                core.PostWebMessageAsString("copied");
            }
            catch (System.Runtime.InteropServices.ExternalException)
            {
                core.PostWebMessageAsString("busy");
            }
        }
    }

    void SavePicture(object? _, CoreWebView2DownloadStartingEventArgs e)
    {
        if (!e.DownloadOperation.Uri.StartsWith("blob:" + Origin + "/") ||
            !Path.GetExtension(e.ResultFilePath).Equals(".png", StringComparison.OrdinalIgnoreCase))
        {
            e.Cancel = true;
            return;
        }
        var filename = Path.GetFileNameWithoutExtension(e.ResultFilePath);
        var folder = verify ? evidence : Path.Combine(AppContext.BaseDirectory, "截图");
        try
        {
            Directory.CreateDirectory(folder);
            e.ResultFilePath = Path.Combine(folder, $"{filename}-{DateTime.Now:yyyyMMdd-HHmmss-fff}.png");
            e.Handled = true;
            var operation = e.DownloadOperation;
            operation.StateChanged += (_, _) =>
            {
                if (web.IsDisposed) return;
                if (operation.State == CoreWebView2DownloadState.Completed) core.PostWebMessageAsString("saved");
                if (operation.State == CoreWebView2DownloadState.Interrupted) core.PostWebMessageAsString("save-failed");
            };
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException)
        {
            e.Cancel = true;
            core.PostWebMessageAsString("save-failed");
        }
    }
}
