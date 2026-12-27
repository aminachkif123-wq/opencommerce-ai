const tools = {
  copy:{title:"Product copy",icon:"✎",help:"Create a clear, honest product description and call to action."},
  seo:{title:"SEO review",icon:"⌕",help:"Draft page metadata and check on-page essentials."},
  audit:{title:"Store checklist",icon:"☷",help:"Review your storefront manually with a structured checklist."},
  social:{title:"Content ideas",icon:"✦",help:"Plan five useful, product-focused social posts."},
  margin:{title:"Profit calculator",icon:"↗",help:"Calculate contribution margin and break-even advertising spend."}
};
const $=id=>document.getElementById(id);
let selected="copy", busy=false, models=[], saved={};
const fieldSets={
  copy:[["name","Product name","e.g. Portable reading light"],["audience","Target audience","e.g. students and late-night readers"],["details","Verified features and details","Materials, dimensions, features…","textarea"]],
  seo:[["name","Page or product title","e.g. Portable reading light"],["keyword","Target search phrase","e.g. rechargeable reading light"],["details","Existing page description","Paste your product details…","textarea"]],
  audit:[["name","Store name","e.g. Your storefront"],["details","Your observations","Paste notes about the store…","textarea"]],
  social:[["name","Product or brand name","e.g. Portable reading light"],["audience","Target audience","Who are you trying to reach?"],["details","Verified product details","What makes it useful?","textarea"]],
  margin:[["price","Selling price","49","number"],["cost","Product cost","12","number"],["shipping","Shipping cost","5","number"],["fee","Payment fee (%)","3","number"],["ads","Ad cost per order","10","number"]]
};
function capture(){return Object.fromEntries(new FormData($("tool-form")).entries());}
function renderTool(key){
  if(busy)return;
  if($("fields").children.length)saved[selected]=capture();
  selected=key;
  $("crumb").textContent=tools[key].title;$("tool-title").textContent=tools[key].title;$("tool-help").textContent=tools[key].help;
  for(const b of $("nav").children){b.classList.toggle("active",b.dataset.key===key);b.setAttribute("aria-current",b.dataset.key===key?"page":"false");}
  $("fields").replaceChildren();
  for(const [name,label,placeholder,type] of fieldSets[key]){
    const l=document.createElement("label");l.htmlFor="field-"+name;l.textContent=label;
    const input=document.createElement(type==="textarea"?"textarea":"input");
    input.id="field-"+name;input.name=name;input.placeholder=placeholder;
    if(type==="number"){input.type="number";input.min="0";input.max=name==="fee"?"100":"1000000000";input.step="0.01";input.required=true;}
    else{input.maxLength=type==="textarea"?4000:200;input.required=name==="name";}
    input.value=saved[key]?.[name]??"";
    $("fields").append(l,input);
  }
  $("model-box").hidden=key==="margin";$("output").hidden=true;$("empty").hidden=false;$("error").textContent="";$("copy").disabled=true;
  $("run").firstChild.textContent=key==="margin"?"Calculate margin ":"Generate output ";
  updateMode();
}
function updateMode(){ $("mode-label").textContent=selected==="margin"?"Calculator":$("ai").checked?"Local AI mode":"Offline mode";$("model").disabled=!$("ai").checked||busy;}
async function status(){
  $("status").textContent="Checking Ollama…";$("refresh").disabled=true;
  try{
    const response=await fetch("/api/status");const result=await response.json();models=result.models||[];
    $("status").textContent=result.connected?(models.length?"Ollama connected":"Ollama: no models"):"Offline ready";
    $("status-dot").classList.toggle("online",!!result.connected);
    const prev=$("model").value;$("model").replaceChildren();
    for(const name of models){const option=document.createElement("option");option.value=name;option.textContent=name;$("model").append(option);}
    if(!models.length){const option=document.createElement("option");option.textContent="No installed model detected";$("model").append(option);$("ai").checked=false;}
    else if(models.includes(prev))$("model").value=prev;
    $("ai").disabled=!models.length||busy;$("model-hint").textContent=models.length?"AI runs locally on your installed model.":"Offline templates work without Ollama.";
  }catch{ $("status").textContent="Local server unavailable";$("ai").checked=false;$("ai").disabled=true;}
  finally{$("refresh").disabled=false;updateMode();}
}
for(const [key,tool] of Object.entries(tools)){
  const b=document.createElement("button");b.type="button";b.dataset.key=key;
  const icon=document.createElement("span");icon.className="nav-icon";icon.textContent=tool.icon;icon.setAttribute("aria-hidden","true");b.append(icon,document.createTextNode(tool.title));b.onclick=()=>renderTool(key);$("nav").append(b);
}
$("ai").onchange=updateMode;$("refresh").onclick=status;
$("tool-form").onsubmit=async event=>{
  event.preventDefault();if(busy)return;
  busy=true;$("run").disabled=true;$("ai").disabled=true;updateMode();$("error").textContent="";$("output").hidden=true;$("empty").hidden=false;$("copy").disabled=true;
  $("run").firstChild.textContent="Working… ";
  try{
    const response=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({tool:selected,data:capture(),ai:$("ai").checked,model:$("model").value})});
    const result=await response.json();if(!response.ok)throw Error(result.error||"Request failed.");
    $("output").textContent=result.output;$("output").hidden=false;$("empty").hidden=true;$("copy").disabled=false;
    $("mode-label").textContent=result.mode==="ollama"?"Local AI result":selected==="margin"?"Calculator":"Offline result";
  }catch(e){$("error").textContent=e.message;}
  finally{busy=false;$("run").disabled=false;$("ai").disabled=!models.length;$("model").disabled=!$("ai").checked;$("run").firstChild.textContent=selected==="margin"?"Calculate margin ":"Generate output ";}
};
$("copy").onclick=async()=>{try{await navigator.clipboard.writeText($("output").textContent);$("copy").textContent="Copied";setTimeout(()=>$("copy").textContent="Copy text",1800);}catch{$("error").textContent="Clipboard unavailable. Select and copy the result manually.";}};
renderTool("copy");status();
