using System.Text.Json;

namespace WuhanCampus;

sealed partial class CampusWindow
{
    async Task Jump(string code)
    {
        // Exercise the same validated view codes as the user's bookmark panel.
        await core.ExecuteScriptAsync($$"""
            (()=>{
              const el=id=>document.getElementById(id)
              if(!el('bookmarks').open)el('share').click()
              el('viewCode').value={{JsonSerializer.Serialize(code)}}
              el('visitView').requestSubmit()
            })()
            """);
        await Expect($"!document.getElementById('bookmarks').open && location.hash==='{code[code.IndexOf('#')..]}' && window.campusProbe?.settled");
    }

    async Task CheckLook()
    {
        // Use plain mouse motion, with no pointer press or modifier key.
        await core.ExecuteScriptAsync("""
            (()=>{
               const canvas=document.querySelector('#stage canvas'), probe=window.campusProbe
               const pose=()=>probe.current.pose, start=pose()
               const motion=(x,y,buttons=0)=>canvas.dispatchEvent(new MouseEvent('mousemove',
                 {bubbles:true,buttons,movementX:x,movementY:y}))
               const unchanged=p=>p.every((v,i)=>v===pose()[i])
               motion(0,0);motion(146,63,1);motion(121,41,2)
               const ignoredDrag=unchanged(start)
               motion(185,95)
               const end=pose()
               dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',cancelable:true}))
               motion(76,-32);motion(189,42)
               window.checkLook=ignoredDrag && unchanged(end) && start.slice(0,3).every((v,i)=>v===end[i]) &&
                 Math.abs(end[3]-start[3])>1 && end[4]<start[4] && probe.support>1.45
               document.getElementById('reset').click()
            })()
            """);
        await Expect("window.checkLook && window.campusProbe?.settled");
    }

    // Dispatch a genuine WebView2 input event only to this isolated client.
    // No desktop-wide mouse input. Release the lock in the change handler.
    async Task<JsonElement> CheckCapture()
    {
        await core.ExecuteScriptAsync("""
            (()=>{
              const canvas=document.querySelector('#stage canvas')
              window.nativeLook={available:!!canvas.requestPointerLock, focused:document.hasFocus(), locked:false, released:false}
              const x=nativeLook
              function done(){
                document.removeEventListener('pointerlockchange',change)
                document.removeEventListener('pointerlockerror',error)
                if(document.pointerLockElement)document.exitPointerLock()
                x.done=true
              }
              function change(){
                if(document.pointerLockElement===canvas){
                  x.locked=true
                  document.exitPointerLock()
                }else if(x.locked){
                  x.released=true
                  done()
                }
              }
              function error(){x.denied=true;done()}
              document.addEventListener('pointerlockchange',change)
              document.addEventListener('pointerlockerror',error)
              setTimeout(done,1150)
            })()
            """);
        foreach (var name in new[] { "mousePressed", "mouseReleased" })
        {
            var input=JsonSerializer.Serialize(new { type=name, x=654, y=421, button="left",
                buttons=name=="mousePressed"?1:0, clickCount=1 });
            await core.CallDevToolsProtocolMethodAsync("Input.dispatchMouseEvent",input);
        }
        await Expect("window.nativeLook?.done && !document.pointerLockElement");
        var result=JsonSerializer.Deserialize<JsonElement>(await core.ExecuteScriptAsync("window.nativeLook"));
        if (result.GetProperty("locked").GetBoolean() && !result.GetProperty("released").GetBoolean())
            throw new InvalidOperationException("Mouse capture did not release.");
        await core.ExecuteScriptAsync("document.getElementById('reset').click()");
        await Expect("campusProbe.settled");
        return result;
    }

    async Task CheckSeasonSwitch()
    {
        // Key release starts a short deceleration. Measure the same static
        // pose on each side of the switch, after both feet have settled.
        await Expect("window.campusProbe.stopped");
        await core.ExecuteScriptAsync("""
            window.warmFloor=campusProbe.support
            window.warmPose=campusProbe.current.pose
            document.getElementById('season').click()
            """);
        foreach (var next in new[] { "winter", "spring" })
        {
            await Expect($"document.body.dataset.season==='{next}' && campusProbe.stopped");
            var diff=await core.ExecuteScriptAsync("""
                ({view:document.body.dataset.view, angles:!document.getElementById('angles').hidden,
                foot:Math.abs(window.warmFloor-campusProbe.support),
                pose:Math.max(...window.warmPose.map((v,i)=>Math.abs(v-campusProbe.current.pose[i])))})
                """);
            var value=JsonSerializer.Deserialize<JsonElement>(diff);
            if (value.GetProperty("view").GetString()!="courtyard" || !value.GetProperty("angles").GetBoolean() ||
                value.GetProperty("foot").GetDouble()>=.0001 || value.GetProperty("pose").GetDouble()>=.0001)
                throw new InvalidOperationException($"Camera moved during {next} switch: {diff}");
            if (next=="winter") await core.ExecuteScriptAsync("document.getElementById('season').click()");
        }
        if (requests.Any(x => x.EndsWith(".glb"))) throw new InvalidOperationException("Season switch requested the campus.");
    }

    async Task<JsonElement> CheckFirstExit(bool lite=false)
    {
        await Jump("?season="+(lite?"winter":"spring")+"#c4/walk@-978.86,15.36,1157.83,-962.86,15.36,1157.51,55");
        await core.ExecuteScriptAsync("""
            (()=>{
              const p=window.campusProbe
              const x=window.crossing={cold:document.body.dataset.campus!=='ready',start:performance.now()}
              p.samples.length=0;p.recording=true
              // Time driver calls in this disposable verification view only.
              const gl=document.querySelector('canvas').getContext('webgl2')
              const methods=['bufferData','texSubImage2D','texImage2D','texStorage2D','generateMipmap','getProgramParameter',
                 'linkProgram','getShaderParameter','useProgram','getUniformLocation','drawElements','drawElementsInstanced']
              const calls=[],saved={}
              for(const k of methods){
                 const f=gl[k].bind(gl)
                 saved[k]=f
                 gl[k]=(...args)=>{
                    const at=performance.now(),result=f(...args)
                    const ms=performance.now()-at
                    if(ms>4)calls.push([k,Math.round(at-x.start),Math.round(ms)])
                    return result
                 }
              }
              dispatchEvent(new KeyboardEvent('keydown',{key:'w',shiftKey:true}))
              function release(){
                if(x.done)return
                dispatchEvent(new KeyboardEvent('keyup',{key:'w'}))
                dispatchEvent(new KeyboardEvent('keyup',{key:'Shift'}))
                p.recording=false
                const h=p.samples.map(v=>v[1])
                x.min=Math.min(...h);x.max=Math.max(...h)
                const dt=p.samples.slice(1).map(([t],i)=>t-p.samples[i][0]).sort((a,b)=>a-b)
                x.frames=h.length;x.p95ms=dt[Math.floor(.95*dt.length)];x.worstMs=dt.at(-1)
                x.slowest=p.samples.slice(1).map(([t,y,tri,calls,step,state],i)=>
                   [Math.round(t-x.start),+(t-p.samples[i][0]).toFixed(1),step,state,calls])
                    .sort((a,b)=>b[1]-a[1]).slice(0,8)
                x.stages=Object.fromEntries(Object.entries(p.bench).map(([k,v])=>[k,Math.round(v-x.start)]))
                Object.assign(gl,saved)
                x.slowCalls=calls.sort((a,b)=>b[2]-a[2]).slice(0,10)
                x.shaders=p.shaderErrors.length
                x.done=true
              }
              function tick(){
                if(x.done)return
                const [east]=p.current.pose
                const at=[east,performance.now()-x.start]
                if(!x.ready&&document.body.dataset.campus==='ready')x.ready=at
                if(p.transition>0&&p.transition<1)x.blended=(x.blended||0)+1
                if(p.transition===1&&!x.integrated)x.integrated=at
                if(p.current.mode==='route'&&p.current.offTrail&&east>-967.31){
                  x.crossed=true;release()
                }else requestAnimationFrame(tick)
              }
              requestAnimationFrame(tick)
              setTimeout(release,12000)
            })()
            """);
        await Expect("window.crossing?.done && campusProbe.settled");
        var result=JsonSerializer.Deserialize<JsonElement>(await core.ExecuteScriptAsync("crossing"));
        File.WriteAllText(Path.Combine(evidence, lite?"exit-lite.json":"exit-full.json"),
            JsonSerializer.Serialize(result,new JsonSerializerOptions { WriteIndented = true }));
        if (result.GetProperty("shaders").GetInt32()!=0 || !result.TryGetProperty("crossed",out _) ||
            !result.TryGetProperty("integrated",out _) ||
            !result.TryGetProperty("blended",out var mixes) || mixes.GetInt32()<2 ||
            result.GetProperty("min").GetDouble()<1.48 ||
            result.GetProperty("max").GetDouble()>1.89)
            throw new InvalidOperationException($"East gate transition: {result}.");
        await Snapshot(lite?"first-crossing-lite":"first-crossing");
        await Jump("?season=spring#c4/walk");
        return result;
    }

    async Task CheckLanding()
    {
        await Jump("?season=winter#xinghu/detail");
        await core.ExecuteScriptAsync("""
            (()=>{
              dispatchEvent(new KeyboardEvent('keydown',{key:'w'}))
              setTimeout(()=>dispatchEvent(new KeyboardEvent('keyup',{key:'w'})),345)
            })()
            """);
        await Expect("campusProbe.free && campusProbe.support>1.49 && campusProbe.support<1.87");
        await Task.Delay(640);
        await Expect("campusProbe.free && campusProbe.support>1.49 && campusProbe.support<1.87");
        await Snapshot("pavilion-landing");
    }

    async Task CheckGate()
    {
        await Jump("?season=spring#c4/walk@-970.83,15.28,1157.63,-954.83,15.28,1157.3,53");
        await core.ExecuteScriptAsync("""
            dispatchEvent(new KeyboardEvent('keydown',{key:'w'}))
            setTimeout(()=>dispatchEvent(new KeyboardEvent('keyup',{key:'w'})),1650)
            """);
        await Expect("campusProbe.current.mode==='route' && campusProbe.current.offTrail && campusProbe.current.pose[0]>-969 && campusProbe.support>1.49");
        await Expect("campusProbe.settled && campusProbe.current.code.startsWith('west-road/walk@')");
        await Task.Delay(850);
        await Snapshot("gate-exit");
        await core.ExecuteScriptAsync("document.getElementById('routePlay').click()");
        await Expect("!campusProbe.current.offTrail && campusProbe.current.code.startsWith('west-road/route@') && +document.getElementById('routeSlider').value>20");
        await core.ExecuteScriptAsync("document.getElementById('routePlay').click();document.getElementById('share').click()");
        await Expect("document.querySelectorAll('#starts button').length===8");
        await core.ExecuteScriptAsync("document.querySelectorAll('#starts button')[4].click()");
        await Expect("campusProbe.current.id==='xinghu' && campusProbe.settled && campusProbe.free && campusProbe.support>1.48");
        await core.ExecuteScriptAsync("history.back()");
        await Expect("campusProbe.current.mode==='route' && campusProbe.settled && campusProbe.support>1.49");
    }

    async Task InspectDistricts(List<JsonElement> results, bool lite)
    {
        // Clean captures come from the actual single-file application.
        var views = new (string name, string code, bool walk)[] {
            ("court", "?season=spring#c4/walk", false),
            ("winter-court", "?season=winter#c4/walk@-978.86,15.36,1157.83,-962.86,15.36,1157.51,55", true),
            ("east-winter", "?season=winter#c4/walk@-972.47,22.45,1149.8,-968.45,15.1,1163.7,58", false),
            ("east-spring", "?season=spring#c4/walk@-972.47,22.45,1149.8,-968.45,15.1,1163.7,58", false),
            ("snow-gate", "?season=winter#west-road/route@19", false),
            ("wheel-tracks", "?season=winter#west-road/route@26", false),
            ("shelter", "?season=spring#c4/walk@-971.5,15.28,1155.76,-968,16.6,1169,53", false),
            ("dorm-road", "?season=spring#west-road/route@26", false),
            ("dorm-windows", "?season=spring#c4/walk@-964.565,14.98,1146.218,-969.143,15.46,1143.912,53", true),
            ("dorm-end", "?season=spring#c4/walk@-963.9,14.81,1138.075,-969.179,18.38,1136.341,64", false),
            ("dorm-south", "?season=winter#c4/walk@-964.2,15.94,1170.846,-968.344,17.05,1172.501,51", false),
            ("lab-road", "?season=spring#west-road/route@77", false),
            ("teaching-road", "?season=spring#west-road/route@272", false),
            ("third-road", "?season=spring#west-road/route@365", false),
            ("third-snow", "?season=winter#west-road/route@365", false),
            ("parking", "?season=winter#west-road/walk@-739.54,13.89,1134.92,-735.78,12.31,1128.84,56", false),
            ("ruts", "?season=winter#west-road/walk@-739.7,13.85,1141.23,-738.66,11.17,1134.65,57", true),
            ("parking-spring", "?season=spring#west-road/walk@-739.32,13.88,1134.64,-735.84,12.1,1140.04,55", false),
            ("snowy-rise", "?season=winter#west-road/route@425", false),
            ("teaching-snow", "?season=winter#west-road/route@272", false),
            ("rise", "?season=spring#west-road/route@425", false),
            ("west-turn", "?season=spring#west-road/route@654", false),
            ("south", "?season=spring#zhuyuan/walk", false),
            ("grandstand", "?season=spring#zhuyuan/detail", false),
            ("trackside", "?season=spring#zhuyuan/walk@-383,14.854,1111,-367,17.7,1107,43", true),
            ("runners", "?season=spring#zhuyuan/walk@-377.92,14.854,1100.31,-373.81,14.18,1099.03,59", false),
            ("practice", "?season=spring#zhuyuan/walk@-401.9,14.854,1173.94,-403.77,14.1,1169.7,55", true),
            ("north", "?season=winter#zhuyuan/walk", false),
            ("winter-field", "?season=winter#zhuyuan/walk@-432.11,14.854,1157.4,-434.5,14.1,1151.3,54", false),
            ("net", "?season=winter#zhuyuan/walk@-381.26,16.58,1194.17,-346,13.44,1128,49", false),
            ("snow-track", "?season=winter#zhuyuan/walk@-417.8,14.842,1190.45,-413,13.25,1187.24,63", false),
            ("lane", "?season=spring#zhuyuan/walk@-449.5,14.85,1146,-455,13.07,1154,63", false),
            ("slope", "?season=spring#west-road/walk", true),
            ("gate", "?season=spring#c4/detail", false),
            ("stairs", "?season=spring#west-road/route@345", true),
            ("lake", "?season=winter#xinghu/walk", true),
            ("pavilion", "?season=winter#xinghu/detail", false),
            ("bridge", "?season=spring#xinghu/walk@-579.61,17.8,1153.99,-575.5,18.3,1138.52,56", true),
            ("street", "?season=winter#lake-road/walk", true),
            ("promenade", "?season=spring#lake-road/detail", false),
            ("lamps", "?season=winter#lake-road/walk@-605.85,17.78,1102.41,-589.44,18.71,1100.9,53", false),
            ("winter-path", "?season=winter#lake-road/detail", false),
            ("cafe", "?season=winter#coffee/walk", true),
            ("terrace", "?season=spring#coffee/detail", false),
            ("apron", "?season=winter#coffee/walk@-558.67,17.78,1096.31,-558.51,17.94,1080,52", true),
            ("grove", "?season=spring#grove/detail", false),
            ("bamboo", "?season=winter#grove/walk", false),
            ("wood-pavilion", "?season=winter#grove/detail", false),
            ("table", "?season=spring#stonegarden/detail", false),
            ("garden", "?season=winter#stonegarden/walk", false)
        };
        await core.ExecuteScriptAsync("document.body.classList.add('clean')");
        foreach (var (name, code, walk) in views)
        {
            if (lite && !walk) continue;
            await Jump(code);
            var file=(lite ? "lite-" : "full-")+name;
            await Snapshot(file);
            var state=await core.ExecuteScriptAsync("""
                (()=>{
                  const p=window.campusProbe
                  const gl=document.querySelector('canvas').getContext('webgl2')
                  return {pose:p.current.pose,above:p.support,free:p.free,season:document.body.dataset.season,shaderErrors:p.shaderErrors,
                          glError:gl.getError(),quality:document.body.dataset.quality,athletes:p.athletes}
                })()
                """);
            var gpuCheck=JsonSerializer.Deserialize<JsonElement>(state);
            if(gpuCheck.GetProperty("glError").GetInt32()!=0 || gpuCheck.GetProperty("shaderErrors").GetArrayLength()>0)
                throw new InvalidOperationException($"WebGL error at {file}: {state}");
            if (name is "practice" or "winter-field" or "south")
            {
                var activity=gpuCheck.GetProperty("athletes");
                if(activity.GetProperty("visible").GetInt32()<2||
                   activity.GetProperty("season").GetInt32()!=(name=="winter-field"?1:0))
                    throw new InvalidOperationException($"No activity at {file}: {state}");
                if(name=="practice"&&!activity.GetProperty("reduce").GetBoolean())
                {
                    await core.ExecuteScriptAsync("window.beforeRun=campusProbe.athletes.lead");
                    await Expect("Math.hypot(...campusProbe.athletes.lead.map((v,i)=>v-window.beforeRun[i]))>.38");
                }
            }
            if (!walk)
            {
                results.Add(JsonSerializer.SerializeToElement(new {file, start=JsonSerializer.Deserialize<JsonElement>(state)}));
                continue;
            }
            // The camera on the west bank looks directly at a balustrade.
            // Strafe along it so the test keeps moving throughout the sample.
            await core.ExecuteScriptAsync($$"""
                (()=>{
                  const p=window.campusProbe
                  const key={{(name=="lake"?"'a'":"'w'")}}
                  p.samples.length=0
                  p.start=performance.now(); p.recording=true
                  dispatchEvent(new KeyboardEvent('keydown',{key}))
                  setTimeout(()=>{
                    dispatchEvent(new KeyboardEvent('keyup',{key}))
                    p.recording=false; p.end=performance.now()
                  },1400)
                })()
                """);
            await Expect("window.campusProbe?.recording===false && campusProbe.samples.length>1");
            var sample=await core.ExecuteScriptAsync("""
                (()=>{
                  const {samples:s,start,end}=campusProbe
                  const heights=s.map(v=>v[1])
                  const dt=s.slice(1).map((p,i)=>p[0]-s[i][0]).sort((a,b)=>a-b)
                  return {frames:s.length,seconds:(end-start)/1000,submittedHz:Math.round(s.length*10000/(end-start))/10,
                          p95ms:dt[Math.floor(dt.length*.95)],min:Math.min(...heights),max:Math.max(...heights),
                          triangles:s[Math.floor(s.length/2)][2],calls:s[Math.floor(s.length/2)][3],
                          pose:campusProbe.current.pose}
                })()
                """);
            var metrics=JsonSerializer.Deserialize<JsonElement>(sample);
            var initial=JsonSerializer.Deserialize<JsonElement>(state);
            results.Add(JsonSerializer.SerializeToElement(new {file,start=initial,movement=metrics}));
            var original=initial.GetProperty("pose");
            var position=metrics.GetProperty("pose");
            double dx=position[0].GetDouble()-original[0].GetDouble(),dz=position[2].GetDouble()-original[2].GetDouble();
            if (metrics.GetProperty("min").GetDouble()<1.48 || metrics.GetProperty("max").GetDouble()>1.88
                || dx*dx+dz*dz<1.3*1.3 || initial.GetProperty("glError").GetInt32()!=0)
                throw new InvalidOperationException($"Walk failed at {file}: {state}, {sample}");
        }
        await core.ExecuteScriptAsync("document.body.classList.remove('clean')");
    }
}
