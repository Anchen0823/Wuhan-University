// Build the single-file Windows client without touching the archived Pages tree.
import {build} from 'vite'
import {execFileSync} from 'node:child_process'
import {copyFile,mkdir,readFile,writeFile,stat} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import {resolve,join} from 'node:path'

if(process.platform!=='win32')throw Error('Run the desktop packager on Windows x64.')
const root=fileURLToPath(new URL('../',import.meta.url))
process.chdir(root)
const env={...process.env,DOTNET_CLI_HOME:resolve('output/dotnet-home'),
 NUGET_PACKAGES:resolve('output/nuget'),DOTNET_CLI_TELEMETRY_OPTOUT:'1',DOTNET_NOLOGO:'1'}
const project='desktop/WuhanCampus.csproj'
const dotnet=(...args)=>execFileSync('dotnet',args,{env,stdio:'inherit',windowsHide:true})
const work=resolve('output/desktop/publish')
const out=resolve('客户端')
const name='武汉大学.exe'
await import('../model/check-public.mjs')
await import('./icon.mjs')
await build()
await import('../model/c4/check.mjs')
await import('../model/walk-check.mjs')
await import('../model/athletics-check.mjs')
const lock=JSON.parse(await readFile('desktop/packages.lock.json','utf8'))
const sdk=lock.dependencies['net8.0-windows7.0']['Microsoft.Web.WebView2'].resolved
const folder=join(env.NUGET_PACKAGES,'microsoft.web.webview2',sdk)
// The local cache is also a NuGet folder feed for completely offline rebuilds.
if(process.argv.includes('--offline')){
 dotnet('restore',project,'--locked-mode','--source',env.NUGET_PACKAGES)
}else{
 dotnet('restore',project,'--locked-mode','--source','https://api.nuget.org/v3/index.json')
}
dotnet('publish',project,'-c','Release','--no-restore','-o',work)
const text=path=>readFile(path,'utf8')
const licenses=await Promise.all([text('public/THIRD_PARTY.txt'),text(join(folder,'LICENSE.txt')),text(join(folder,'NOTICE.txt'))])
await mkdir(out,{recursive:true})
await writeFile(join(out,'第三方许可.txt'),licenses.join('\n\n')+'\n')
await copyFile('desktop/使用说明.txt',join(out,'使用说明.txt'))
await copyFile(join(work,name),join(out,name))
console.log(join(out,name),(await stat(join(out,name))).size,'bytes')
