/* Public learning-resource registry: render approved items only, no private data. */
(()=>{'use strict';
const grid=document.getElementById('resourcesGrid');if(!grid)return;
const labels={'class-registration':'Pendaftaran',course:'Kelas',video:'Video',template:'Template',application:'Aplikasi',document:'Dokumen',audio:'Audio',product:'Produk digital'};
function safeUrl(v){
 if(typeof v!=='string'||!v||/[\\\s<>]/.test(v))return '';
 if(/^(?!\/)(?!.*(?:^|\/)\.\.(?:\/|$))[A-Za-z0-9._/-]+$/.test(v)&&!v.includes('//'))return v;
 try{const u=new URL(v);return u.protocol==='https:'&&!u.username&&!u.password&&['docs.google.com','youtube.com','www.youtube.com','youtu.be','drive.google.com','cuan74468-ux.github.io'].includes(u.hostname)?u.href:''}catch{return ''}
}
function node(tag,text,cls){const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n;}
fetch('data/resources.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('resources');return r.json()}).then(data=>{
 if(data.schemaVersion!==1||!Array.isArray(data.resources))throw Error('schema');
 const ids=new Set(),f=document.createDocumentFragment();
 for(const item of data.resources){
  if(item.status!=='published'||item.access!=='free'||!['class-registration','course'].includes(item.type)||ids.size>=12)continue;
  const url=safeUrl(item.url);
  if(!url||!Object.hasOwn(labels,item.type)||typeof item.id!=='string'||ids.has(item.id)||typeof item.title!=='string'||!item.title.trim()||typeof item.description!=='string')throw Error('resource');
  ids.add(item.id);
  const a=node('a','','resource');a.href=url;
  if(url.startsWith('https:')){a.target='_blank';a.rel='noopener noreferrer';}
  const icon=node('span',labels[item.type].slice(0,1),'resource-icon');icon.setAttribute('aria-hidden','true');
  const body=node('div');body.append(node('span',labels[item.type],'eyebrow'),node('h3',item.title),node('p',item.description));
  if(item.requiresAccount)body.append(node('p','Akun Google diperlukan.','muted'));
  a.append(icon,body,node('span','↗'));f.append(a);
 }
 if(ids.size)grid.replaceChildren(f);
}).catch(()=>{/* static approved resources remain visible */});
})();