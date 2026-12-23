using Microsoft.Web.WebView2.Core;
using System.Text.Json;

namespace WuhanCampus;

// Packaged-client smoke test. Uses the actual executable and its WebGL
// surface. No web server, test site, remote debugging port or user profile.
sealed partial class CampusWindow
{
    async Task Expect(string js, int timeout = 24000)
    {
        var deadline = launch.ElapsedMilliseconds + timeout;
        while (launch.ElapsedMilliseconds < deadline)
        {
            if (await core.ExecuteScriptAsync("Boolean(" + js + ")") == "true") return;
            await Task.Delay(65);
        }
        var status = await core.ExecuteScriptAsync("({url:location.href,body:document.body?.innerText?.slice(0,220),state:document.body?.dataset})");
        throw new InvalidOperationException($"Timeout: {js}. {status}. Resources: {string.Join(", ", requests)}. Missing: {string.Join(", ", missing)}");
    }

    async Task Snapshot(string view)
    {
        await Task.Delay(420);
        await using var output = File.Create(Path.Combine(evidence, view + ".png"));
        await core.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png, output);
    }

    async Task VerifyGates()
    {
        await Expect("document.body?.dataset.ready==='true' && window.campusProbe?.settled");
        await CheckFirstExit();
        await core.ExecuteScriptAsync("document.getElementById('quality').click()");
        await Expect("document.body?.dataset.quality==='lite' && campusProbe.settled");
        await CheckFirstExit(true);
        await core.ExecuteScriptAsync("document.getElementById('quality').click()");
        await Expect("document.body?.dataset.quality==='full' && campusProbe.settled");
    }

    async Task Verify()
    {
        var outputPath = Path.Combine(evidence, "client.json");
        var shots = new List<string>();
        var run = DateTime.UtcNow;
        await Expect("document.body?.dataset.ready==='true' && document.body.classList.contains('walking')");
        var startupMs = launch.ElapsedMilliseconds;
        if (requests.Any(x => x.EndsWith(".glb"))) throw new InvalidOperationException("GLB requested on startup.");
        var initialRequests = requests.ToArray();
        var device = await core.ExecuteScriptAsync("""
            (()=>{
              const gl=document.querySelector('canvas').getContext('webgl2')
              const ext=gl.getExtension('WEBGL_debug_renderer_info')
              return {gpu:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'WebGL2',
                width:gl.drawingBufferWidth,height:gl.drawingBufferHeight,quality:document.body.dataset.quality,
                offline:window.__WHU_LOCAL__,error:gl.getError()}
            })()
            """);
        await Task.Delay(540);
        var startupErrors=await core.ExecuteScriptAsync("window.campusProbe.shaderErrors");
        if (startupErrors!="[]") throw new InvalidOperationException("Court shader error: "+startupErrors);
        await Snapshot("arrival");
        await CheckLook();
        var pointerCapture = await CheckCapture();
        // Count submitted frames, not just browser animation callbacks. The
        // small wrapper is installed inside this test page only.
        await core.ExecuteScriptAsync("""
            (()=>{
              const gl=document.querySelector('canvas').getContext('webgl2'),draw=gl.drawArrays.bind(gl)
              const t=window.frameSample={ticks:[],start:performance.now()}
              // The sky is the one non-indexed triangle per courtyard view.
              // Ignore the reflected pass, which has its own framebuffer.
              gl.drawArrays=(...args)=>{
                if(args[0]===gl.TRIANGLES && args[1]===0 && args[2]===3 && !gl.getParameter(gl.FRAMEBUFFER_BINDING)){
                  t.ticks.push(performance.now())
                }
                return draw(...args)
              }
              dispatchEvent(new KeyboardEvent('keydown',{key:'w'}))
              setTimeout(()=>{
                dispatchEvent(new KeyboardEvent('keyup',{key:'w'}))
                gl.finish()
                t.end=performance.now()
                t.draws=t.ticks.length
                gl.drawArrays=draw
              },2200)
            })()
            """);
        await Expect("window.frameSample?.end");
        await Expect("window.frameSample?.draws>1");
        var motion=await core.ExecuteScriptAsync("""
            (()=>{
               const {ticks,start,end,draws}=window.frameSample
               const durations=ticks.slice(1).map((v,i)=>v-ticks[i]).sort((a,b)=>a-b)
               return {draws,seconds:(end-start)/1000,submittedHz:Math.round(draws*10000/(end-start))/10,
                       p95ms:durations[Math.floor(durations.length*.95)]}
            })()
            """);
        await CheckSeasonSwitch();
        var gateTransition = await CheckFirstExit();
        await core.ExecuteScriptAsync("document.getElementById('reset').click();document.getElementById('angles').click()");
        await Expect("document.getElementById('newCourt').naturalWidth>0&&document.getElementById('oldCourt').naturalWidth>0");
        await Snapshot("compare");
        await core.ExecuteScriptAsync("document.querySelectorAll('#shots button')[4].click()");
        await Expect("document.getElementById('newCourt').currentSrc.includes('east.webp') && document.getElementById('newCourt').naturalWidth>0");
        await Expect("document.getElementById('stand').getBoundingClientRect().bottom<=document.getElementById('courtPanel').getBoundingClientRect().bottom");
        await Snapshot("east-preview");
        await core.ExecuteScriptAsync("document.getElementById('stand').click()");
        await Expect("window.campusProbe?.settled && campusProbe.free && Math.abs(campusProbe.support-1.68)<.015");
        await Snapshot("east-walk");
        await core.ExecuteScriptAsync("document.getElementById('angles').click()");
        await core.ExecuteScriptAsync("document.querySelectorAll('#shots button')[1].click();document.getElementById('stand').click()");
        await Expect("location.hash.includes('@')");
        await Snapshot("shelter");
        await core.ExecuteScriptAsync("document.getElementById('save').click()");
        await Task.Delay(800);
        await core.ExecuteScriptAsync("document.getElementById('startRoute').click()");
        await Expect("document.body.classList.contains('on-route') && document.body.dataset.view==='integrated'");
        foreach (int m in new[] { 17, 345, 542, 650 })
        {
            await core.ExecuteScriptAsync($"var bar=document.getElementById('routeSlider');bar.value={m};bar.dispatchEvent(new Event('input'))");
            await Expect($"document.getElementById('routeDist').innerText.startsWith('{m} /')");
            await Snapshot("route-" + m);
            shots.Add(JsonSerializer.Deserialize<string>(await core.ExecuteScriptAsync("document.getElementById('routeLabel').innerText"))!);
        }
        await core.ExecuteScriptAsync("document.getElementById('routeClose').click()");
        await Expect("document.body.classList.contains('walking')");
        await core.ExecuteScriptAsync("document.getElementById('season').click()");
        await Expect("document.body.dataset.season==='winter' && document.body.dataset.view==='campus'");
        await Snapshot("snow");
        await core.ExecuteScriptAsync("document.getElementById('season').click();document.getElementById('wide').click()");
        await Expect("location.hash==='#all' && document.body.dataset.view==='campus'");
        await Task.Delay(2350);
        await Snapshot("campus");
        await core.ExecuteScriptAsync("document.getElementById('directory').click()");
        await Expect("document.querySelector('#map img').naturalWidth>0");
        await Snapshot("guide");
        await core.ExecuteScriptAsync("document.querySelector('#guide').close();history.back()");
        await Expect("document.body.classList.contains('walking')");
        await Expect("document.querySelector('canvas').getContext('webgl2').getError()===0");
        await core.ExecuteScriptAsync("document.getElementById('share').click();document.getElementById('viewName').value='复测机位';document.getElementById('saveView').requestSubmit()");
        await Expect("document.querySelector('#savedViews button')?.textContent==='复测机位'");
        await Snapshot("bookmarks");
        await core.ExecuteScriptAsync("document.getElementById('bookmarks').close()");
        await CheckGate();
        await CheckLanding();
        var scenes = new List<JsonElement>();
        await InspectDistricts(scenes, false);
        await Jump("#c4/walk");
        await core.ExecuteScriptAsync("document.getElementById('quality').click()");
        await Expect("document.body?.dataset.quality==='lite' && document.body.classList.contains('walking')");
        await Task.Delay(500);
        await Snapshot("lite");
        var liteTransition = await CheckFirstExit(true);
        await InspectDistricts(scenes, true);
        await Jump("#c4/walk");
        await core.ExecuteScriptAsync("document.getElementById('share').click();document.querySelector('#savedViews button').click()");
        await Expect("!document.getElementById('bookmarks').open && document.body.classList.contains('walking')");
        await core.ExecuteScriptAsync("document.getElementById('quality').click()");
        await Expect("document.body?.dataset.quality==='full' && document.body.classList.contains('walking')");
        await core.ExecuteScriptAsync("document.getElementById('full').click()");
        await Task.Delay(260);
        if (!full) throw new InvalidOperationException("Fullscreen did not open.");
        await core.ExecuteScriptAsync("document.getElementById('full').click()");
        await Task.Delay(260);
        if (full) throw new InvalidOperationException("Fullscreen did not close.");
        var saves = Directory.EnumerateFiles(evidence, "武汉大学*.png").Where(path =>
            File.GetLastWriteTimeUtc(path) >= run.AddSeconds(-1) && new FileInfo(path).Length > 4096).Count();
        var result = new {
            startupMs, movement = JsonSerializer.Deserialize<JsonElement>(motion), device = JsonSerializer.Deserialize<JsonElement>(device),
            resources=files.Count, initialRequests, pointerCapture, gateTransition, liteTransition, shots, saves, missing, scenes,
            loaded= requests.Distinct().OrderBy(s=>s).ToArray()
        };
        File.WriteAllText(outputPath, JsonSerializer.Serialize(result, new JsonSerializerOptions { WriteIndented = true }));
        if (saves == 0 || missing.Count > 0) throw new InvalidOperationException("Check downloads and resources in client.json.");
        // The previous diagnostic becomes stale only after all checks pass.
        var priorError = Path.Combine(evidence, "error.txt");
        if (File.GetLastWriteTimeUtc(priorError) < run) File.Delete(priorError);
    }
}
