/* Unified read-only catalog; no framework or server. */
(()=>{'use strict';
const $=id=>document.getElementById(id),grid=$('allResults');if(!grid)return;
const labels={ebook:'eBook',class:'Kelas',app:'Aplikasi',template:'Template',video:'Video',article:'Panduan',document:'Dokumen',audio:'Audio',product:'Produk digital'};
let page=1;const PAGE_SIZE=12;
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
function safe(v){if(typeof v!=='string'||!v)return '';if(/^[A-Za-z0-9._/-]+$/.test(v)&&!v.startsWith('/')&&!v.split('/').some(p=>!p||p==='.'||p==='..'))return v;return /^https:\/\/(?:docs\.google\.com|drive\.google\.com|(?:www\.)?youtube\.com|youtu\.be|cuan74468-ux\.github\.io|github\.com)\/[^\s<>"'\\]*$/.test(v)&&!/[?&](?:token|key|access_token|password)=/i.test(v)?v:'';}
function select(items,q='',type='',cat='',requested=1){q=q.trim().toLocaleLowerCase('id-ID');const filtered=items.filter(x=>(!type||type===x.type)&&(!cat||cat===x.category)&&(!q||[x.title,x.description,x.category,x.author||''].some(v=>String(v).toLocaleLowerCase('id-ID').includes(q))));const pages=Math.max(1,Math.ceil(filtered.length/PAGE_SIZE)),current=Math.max(1,Math.min(pages,Number.isInteger(requested)?requested:1));return {items:filtered.slice((current-1)*PAGE_SIZE,current*PAGE_SIZE),count:filtered.length,pages,current};}
function validate(data){if(data.schemaVersion!==1||!Array.isArray(data.items))throw Error('Format katalog');const ids=new Set();return data.items.map(x=>{if(!x||typeof x.id!=='string'||ids.has(x.id)||!Object.hasOwn(labels,x.type)||!['title','description','category'].every(k=>typeof x[k]==='string'&&x[k].trim())||!safe(x.url))throw Error('Data koleksi');ids.add(x.id);return {...x,url:safe(x.url)};});}
function anchor(x,text,cls){const a=el('a',text,cls);a.href=x.url;if(x.url.startsWith('https:')){a.target='_blank';a.rel='noopener noreferrer';}return a;}
function card(x){const a=el('article',undefined,'catalog-result'),d=el('div'),h=el('h2');h.append(anchor(x,x.title));d.append(el('span',labels[x.type]+' · '+x.category,'eyebrow'),h,el('p',x.description));if(x.requiresAccount)d.append(el('p','Akun diperlukan.','muted'));a.append(d,anchor(x,x.type==='ebook'?'Detail buku':x.type==='class'?'Daftar / buka kelas':'Buka materi','button'));return a;}
window.LINGGAU_CATALOG=Object.freeze({select,validate});
fetch('data/catalog.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('HTTP');return r.json()}).then(data=>{
 const items=validate(data);
 for(const [key,values] of [['allType',[...new Set(items.map(x=>x.type))].map(t=>[t,labels[t]])],['allCategory',[...new Set(items.map(x=>x.category))].sort((a,b)=>a.localeCompare(b,'id')).map(t=>[t,t])]])for(const [value,title] of values){const opt=el('option',title);opt.value=value;$(key).append(opt);}
 function render(){const result=select(items,$('allSearch').value,$('allType').value,$('allCategory').value,page);page=result.current;const f=document.createDocumentFragment();for(const x of result.items)f.append(card(x));if(!result.count)f.append(el('p','Tidak ada materi yang sesuai.','catalog-empty'));grid.replaceChildren(f);$('allCount').textContent=result.count+' dari '+items.length+' materi';$('allPager').hidden=result.pages<=1;$('allPrev').disabled=page===1;$('allNext').disabled=page===result.pages;$('allPage').textContent='Halaman '+page+' dari '+result.pages;}
 for(const [id,event] of [['allSearch','input'],['allType','change'],['allCategory','change']])$(id).addEventListener(event,()=>{page=1;render()});$('allPrev').addEventListener('click',()=>{page--;render()});$('allNext').addEventListener('click',()=>{page++;render()});$('allFilters').hidden=false;render();
}).catch(()=>{$('allError').hidden=false;});
})();
