const API="/api/tasks";
const form=document.querySelector("#task-form"),list=document.querySelector("#task-list"),message=document.querySelector("#message");
async function request(url,options={}){const r=await fetch(url,options);if(!r.ok){let e={};try{e=await r.json()}catch{}throw new Error(e.detail||"Ошибка запроса");}return r.status===204?null:r.json();}
function el(tag,txt,cls){const n=document.createElement(tag);n.textContent=txt;if(cls)n.className=cls;return n;}
async function loadTasks(){
 try{
  const params=new URLSearchParams();const completed=document.querySelector("#filter").value,priority=document.querySelector("#filter-priority").value,q=document.querySelector("#search").value.trim();
  if(completed!=="")params.set("completed",completed);if(priority)params.set("priority",priority);if(q)params.set("q",q);
  const tasks=await request(`${API}?${params}`);list.replaceChildren();
  if(!tasks.length)list.append(el("p","Пока задач нет. Добавь первую!"));
  for(const t of tasks){
   const card=el("article","",`task-card${t.completed?" done":""}`);card.append(el("h3",t.title),el("p",t.description||"Без описания"),el("p",`Приоритет: ${t.priority} · ID: ${t.id}`));
   const actions=el("div","","actions"),toggle=el("button",t.completed?"Вернуть в работу":"Выполнено"),edit=el("button","Редактировать","edit"),del=el("button","Удалить","delete");
   toggle.onclick=async()=>{await request(`${API}/${t.id}`,{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify({...t,completed:!t.completed})});loadTasks();};
   edit.onclick=async()=>{const title=prompt("Новое название:",t.title);if(title===null)return;const description=prompt("Описание:",t.description);if(description===null)return;await request(`${API}/${t.id}`,{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify({...t,title,description})});loadTasks();};
   del.onclick=async()=>{if(confirm("Удалить задачу?")){await request(`${API}/${t.id}`,{method:"DELETE"});loadTasks();}};
   actions.append(toggle,edit,del);card.append(actions);list.append(card);
  }
  const s=await request("/api/stats");document.querySelector("#stats").textContent=`Всего: ${s.total} · Выполнено: ${s.completed} · Осталось: ${s.pending}`;
  message.textContent=`Загружено задач: ${tasks.length}`;
 }catch(e){message.textContent=e.message;}
}
form.addEventListener("submit",async e=>{e.preventDefault();try{await request(API,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({title:document.querySelector("#title").value,description:document.querySelector("#description").value,priority:document.querySelector("#priority").value})});form.reset();await loadTasks();message.textContent="Задача добавлена";}catch(e){message.textContent=e.message;}});
document.querySelector("#refresh").onclick=loadTasks;
["#filter","#filter-priority"].forEach(s=>document.querySelector(s).addEventListener("change",loadTasks));
document.querySelector("#search").addEventListener("input",()=>{clearTimeout(window.searchTimer);window.searchTimer=setTimeout(loadTasks,250);});
loadTasks();
