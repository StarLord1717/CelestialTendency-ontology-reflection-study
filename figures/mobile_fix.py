# Purpose: Post-processes the figure HTML: loads Plotly from a script tag and adds the phone layout.
# Used for site page: P3 Results (all figures)
"""mobile_fix.py (12-09): plotly inline -> CDN (mobile browsers die on 4.6 MB inline JS);
add a phone layout (<800 px): 3D on top half, cosine panel below, legend horizontal under the figure."""
import re, sys
CDN = '<script src="https://cdn.jsdelivr.net/npm/plotly.js-dist-min@4.1.1/plotly.min.js"></script>'
MOB = r"""<style>@media (max-width:799px){body{padding:0 8px!important;font-size:15px}table{display:block;overflow-x:auto;font-size:13px}h2{font-size:18px}}</style>"""
PRE = r"""<script>(function(){if(!window.Plotly||Plotly.__ctwrap)return;Plotly.__ctwrap=1;var _n=Plotly.newPlot;
function wr(x,n){if(!x)return x;x=String(x).replace(/<br>/g,' ');var o='',c=0;x.split(' ').forEach(function(w){if(c+w.length>n&&c>0){o+='<br>';c=0;}else if(c>0){o+=' ';c++;}o+=w;c+=w.length;});return o;}
function nl(x){return x?String(x).split('<br>').length:0;}
Plotly.newPlot=function(gd,data,L,cfg){try{var el=typeof gd==='string'?document.getElementById(gd):gd,W=window.innerWidth;L=L||{};
 if(window.__ctExt&&el&&!el.__cap){el.__cap=1;var T=L.title&&L.title.text!==undefined?L.title.text:(L.title||''),A=L.annotations||[],m=W<800,es=function(x){return String(x||'').replace(/<(?!\/?br\s*\/?>)/g,'&lt;');};
  var d=document.createElement('div');d.style.cssText='font-family:"Open Sans",verdana,arial,sans-serif;color:#2a3f5f;text-align:center;padding:10px 8px 0;line-height:1.35';
  d.innerHTML='<div style="font-size:'+(m?12:17)+'px;margin-bottom:6px">'+es(T)+'</div>'+A.slice(0,window.__ctExt===2?0:2).map(function(x){return '<div style="font-size:'+(m?10:14)+'px;margin:2px 0">'+es(x.text)+'</div>';}).join('');
  el.parentNode.insertBefore(d,el);L.title={text:''};L.annotations=window.__ctExt===2?A:A.slice(2);if(window.__ctExt===2){L.margin=Object.assign({},L.margin||{},{t:m?70:60});}else if(!m){L.margin=Object.assign({},L.margin||{},{t:30,b:150});if(L.sliders&&L.sliders.length)L.sliders[0].pad={t:110};if(L.updatemenus&&L.updatemenus.length)L.updatemenus[0].pad={t:110,r:10};}}
 if(W>=800){if(L.scene)L.scene.camera={eye:{x:1.39,y:1.39,z:1.39}};
  if(!L.scene&&(!window.__ctExt||window.__ctExt===2)){var t0=L.title&&L.title.text!==undefined?L.title.text:(L.title||'');if(t0){L.title=Object.assign({},typeof L.title==='object'?L.title:{},{text:wr(t0,Math.floor(W/10))});}
   L.annotations=(L.annotations||[]).map(function(x){return Object.assign({},x,{text:wr(x.text,Math.floor(W/9))});});
   if(t0){var h=L.height||900,a0=L.annotations.length?nl(L.annotations[0].text):0;L.title.yref='container';L.title.yanchor='top';L.title.y=1-22/h;L.margin=Object.assign({},L.margin||{},{t:34+nl(L.title.text)*22+a0*18+8});}}}
 else{var t=L.title&&L.title.text!==undefined?L.title.text:(L.title||'');L.title={text:wr(t,Math.floor(W/8)),font:{size:12},x:0.5,xanchor:'center',yref:'container',yanchor:'top'};
  var a=(L.annotations||[]).map(function(x){return Object.assign({},x,{text:wr(x.text,Math.floor(W/7)),font:{size:10}});});
  var tl=nl(L.title.text);
  L.legend={orientation:'h',x:0,y:L.scene?-0.04:-0.09,yanchor:'top',font:{size:10}};
  if(L.scene){L.height=Math.round(W*2.6);L.scene.camera={eye:{x:1.11,y:1.11,z:0.83}};L.scene.domain={x:[0.02,0.98],y:[0.50,0.95]};
   L.xaxis=Object.assign(L.xaxis||{},{domain:[0.14,0.94]});L.yaxis=Object.assign(L.yaxis||{},{domain:[0.06,0.42]});
   if(a.length>=2){a[0].x=0.5;a[0].y=1;a[0].xanchor='center';a[0].yanchor='bottom';a[1].x=0.5;a[1].y=0.44;a[1].xanchor='center';}
   (data||[]).forEach(function(d){if(d.type==='heatmap')d.showscale=false;if(d.type==='scatter3d')d.textfont=Object.assign(d.textfont||{},{size:9});});
   L.margin={l:30,r:4,b:160,t:24+tl*16+(a.length?nl(a[0].text)*13:0)};
  }else{L.height=Math.max(L.height||900,1300);L.margin={l:30,r:4,b:260,t:34+tl*16+14};}
  L.annotations=a;
  var um=L.updatemenus,sd=L.sliders;if(um&&um.length){Object.assign(um[0],{direction:'down',xanchor:'left',y:0,yanchor:'top',pad:{t:50,r:0}});
   if(sd&&sd.length){var pw=W-32-L.margin.l-L.margin.r,bw=66,gap=8,sl=Math.min(0.82*pw,pw*1.1-bw-gap),x0=((W-32)-(bw+gap+sl))/2-L.margin.l;um[0].x=x0/pw;Object.assign(sd[0],{x:(x0+bw+gap)/pw,len:sl/pw,pad:{t:50,l:0,r:0}});}}
  L.title.y=1-18/L.height;L.margin.t+=10;cfg=Object.assign({},cfg||{},{displayModeBar:false});
  if(el){el.style.height=L.height+'px';if(el.parentElement)el.parentElement.style.height='auto';}}
 }catch(e){}return _n.apply(this,[gd,data,L,cfg]);};})();</script>"""
for f in sys.argv[1:]:
    t = open(f, encoding="utf-8").read()
    t = re.sub(r'<script>\s*/\*\*\s*\* plotly\.js v[\s\S]*?</script>', lambda m: CDN, t, count=1)
    if "plotly.min.js" not in t and "plotly.js v" not in t:
        t = t.replace("<script", CDN + "<script", 1)
    if "__ctwrap" not in t and ("traj37v2_" in f or "traj362_" in f): t = re.sub(r'(<script[^>]*src="[^"]*plotly[^"]*\.js"[^>]*></script>)', lambda m: m.group(1) + ("<script>window.__ctExt=2</script>" if "layers" in f else "<script>window.__ctExt=1</script>"), t, count=1)
    if "__ctwrap" not in t: t = re.sub(r'(<script[^>]*src="[^"]*plotly[^"]*\.js"[^>]*></script>)', lambda m: m.group(1) + PRE, t, count=1)
    if "max-width:799px" not in t: t = t.replace("</body>", MOB + "</body>")
    open(f, "w", encoding="utf-8").write(t); print(f, len(t))
