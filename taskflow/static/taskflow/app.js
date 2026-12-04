const $ = (s) => document.querySelector(s);
let me = null, allTasks = [], currentFilter = "active";
function csrf(){const m=document.cookie.match(/csrftoken=([^;]+)/);return m?decodeURIComponent(m[1]):"";}
async function api(url, options={}) {
  const headers={"Content-Type":"application/json","X-CSRFToken":csrf(),...(options.headers||{})};
  const response=await fetch(url,{credentials:"same-origin",...options,headers});
  if(response.status===204)return null;
  const data=await response.json().catch(()=>({}));
  if(!response.ok)throw new Error(data.detail||JSON.stringify(data)||"Request failed");
  return data;
}
function toast(msg){const el=$("#toast");el.textContent=msg;el.classList.remove("hidden");setTimeout(()=>el.classList.add("hidden"),3000);}
function esc(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function init(){
  try{
    me=await api("/api/profile/");
       $("#user-chip").textContent=`${me.first_name} ${me.last_name} · ${me.role_display}`;
    $("#greeting").textContent=`Welcome back, ${me.first_name||me.username}`;
    $("#profile-name").textContent=`${me.first_name} ${me.last_name}`;
    $("#profile-role").textContent=me.role_display;
    $("#avatar").textContent=(me.first_name||me.username).charAt(0).toUpperCase();
    if(["admin","super_admin"].includes(me.role)){
      $("#new-task-btn").classList.remove("hidden");$("#users-nav").classList.remove("hidden");$("#users").classList.remove("hidden");
    }
    await Promise.all([loadTasks(),loadNotifications()]);
    if(["admin","super_admin"].includes(me.role)) await loadUsers();
  }catch(e){toast(e.message);}
}
async function loadTasks(){
  allTasks=await api("/api/tasks/");
  const active=allTasks.filter(t=>t.status!=="completed"), completed=allTasks.filter(t=>t.status==="completed");
  $("#stat-total").textContent=allTasks.length;
  $("#stat-pending").textContent=allTasks.filter(t=>t.status==="pending").length;
  $("#stat-progress").textContent=allTasks.filter(t=>["accepted","in_progress"].includes(t.status)).length;
  $("#stat-completed").textContent=completed.length;
  renderTasks();
}
function renderTasks(){
  const list=allTasks.filter(t=>currentFilter==="completed"?t.status==="completed":t.status!=="completed");
  if(!list.length){$("#task-list").innerHTML='<p class="muted">Nothing here yet. You’re all caught up.</p>';return;}
  $("#task-list").innerHTML=list.map(t=>{
    let actions="";
    if(t.assigned_to===me.id && t.status!=="completed"){
      if(t.status==="pending")actions+='<button class="mini-btn" data-action="accept" data-id="'+t.id+'">Accept</button>';
      if(t.status==="accepted")actions+='<button class="mini-btn" data-action="start" data-id="'+t.id+'">Start</button>';
      if(["accepted","in_progress"].includes(t.status))actions+='<button class="mini-btn" data-action="complete" data-id="'+t.id+'">Complete</button>';
    }
    if(["admin","super_admin"].includes(me.role) && (me.role==="super_admin" || t.created_by===me.id)){
      actions+='<button class="mini-btn" data-action="edit" data-id="'+t.id+'">Edit</button><button class="mini-btn" data-action="delete" data-id="'+t.id+'">Delete</button>';
    }
    return `<div class="task-row"><div><div class="task-title">${esc(t.title)}</div><div class="task-desc">${esc(t.description)}</div><div class="task-meta"><span class="badge ${esc(t.priority)}">${esc(t.priority)}</span><span class="badge ${esc(t.status)}">${esc(t.status.replace("_"," "))}</span><span class="badge">Due: ${esc(t.due_date||"—")}</span></div></div><div class="task-actions">${actions}</div></div>`;
  }).join("");
}
async function loadNotifications(){
  const data=await api("/api/notifications/");
  $("#notifications").innerHTML=data.length?data.slice(0,6).map(n=>`<div class="notice">${esc(n.message)}<small>${new Date(n.created_at).toLocaleString()}</small></div>`).join(""):'<p class="muted">No notifications yet.</p>';
}
async function loadUsers(){
  const users=await api("/api/users/");
  const visible = users.filter(u=>u.role!=="super_admin" || me.role==="super_admin");
  $("#user-list").innerHTML=visible.map(u=>`<tr><td><strong>${esc(u.first_name)} ${esc(u.last_name)}</strong><br><span class="muted">@${esc(u.username)}</span></td><td>${esc(u.email)}</td><td>${esc(u.department||"—")}</td><td><span class="badge">${u.is_active?"Active":"Inactive"}</span></td><td><button class="mini-btn" data-user-action="edit" data-id="${u.id}">Edit</button> ${u.role==="employee"?(u.is_active?`<button class="mini-btn" data-user-action="deactivate" data-id="${u.id}">Deactivate</button>`:`<button class="mini-btn" data-user-action="activate" data-id="${u.id}">Activate</button>`):""} ${me.role==="super_admin"&&u.role!=="super_admin"?`<select class="role-select" data-role-user="${u.id}"><option value="employee" ${u.role==="employee"?"selected":""}>Employee</option><option value="admin" ${u.role==="admin"?"selected":""}>Admin</option></select>`:""}</td></tr>`).join("");
  const options=users.filter(u=>u.role==="employee"&&u.is_active).map(u=>`<option value="${u.id}">${esc(u.first_name)} ${esc(u.last_name)} (@${esc(u.username)})</option>`).join("");
  $("#assignee").innerHTML=options; $("#edit-assignee").innerHTML=options;
}
document.addEventListener("click",async e=>{
  const tab=e.target.closest("[data-filter]");if(tab){currentFilter=tab.dataset.filter;document.querySelectorAll(".tab").forEach(x=>x.classList.toggle("active",x===tab));renderTasks();return;}
  const close=e.target.closest("[data-close]");if(close){$("#"+close.dataset.close).classList.add("hidden");return;}
  const action=e.target.closest("[data-action]");if(action){
    try{const id=action.dataset.id,a=action.dataset.action;
      if(a==="delete"){if(!confirm("Delete this task?"))return;await api(`/api/tasks/${id}/`,{method:"DELETE"});}
      else if(a==="edit"){const t=allTasks.find(x=>x.id===Number(id));const f=$("#edit-task-form");Object.entries({id:t.id,title:t.title,description:t.description,assigned_to:t.assigned_to,priority:t.priority,due_date:t.due_date||""}).forEach(([k,v])=>f.elements[k].value=v);$("#edit-task-modal").classList.remove("hidden");return;}
      else await api(`/api/tasks/${id}/${a}/`,{method:"POST",body:"{}"});
      toast("Task updated.");await loadTasks();
    }catch(err){toast(err.message);}return;
  }
  const ua=e.target.closest("[data-user-action]");if(ua){
    try{
      if(ua.dataset.userAction==="edit"){
        const users=await api("/api/users/");const u=users.find(x=>x.id===Number(ua.dataset.id));const f=$("#edit-user-form");
        Object.entries({id:u.id,first_name:u.first_name,last_name:u.last_name,email:u.email,department:u.department||"",description:u.description||""}).forEach(([k,v])=>f.elements[k].value=v);
        $("#edit-user-modal").classList.remove("hidden");return;
      }
      await api(`/api/users/${ua.dataset.id}/${ua.dataset.userAction}/`,{method:"POST",body:"{}"});toast("Employee updated.");await loadUsers();
    }catch(err){toast(err.message);}
  }
  const roleSelect=e.target.closest("[data-role-user]");if(roleSelect){
    try{await api(`/api/users/${roleSelect.dataset.roleUser}/change_role/`,{method:"POST",body:JSON.stringify({role:roleSelect.value})});toast("Role updated.");await loadUsers();}
    catch(err){toast(err.message);await loadUsers();}
  }
});
$("#new-task-btn").addEventListener("click",()=>$("#task-modal").classList.remove("hidden"));
$("#add-user-btn").addEventListener("click",()=>$("#user-modal").classList.remove("hidden"));
$("#task-form").addEventListener("submit",async e=>{
  e.preventDefault();const f=new FormData(e.target);const body=Object.fromEntries(f.entries());body.assigned_to=Number(body.assigned_to);
  if(!body.due_date)delete body.due_date;
  try{await api("/api/tasks/",{method:"POST",body:JSON.stringify(body)});e.target.reset();$("#task-modal").classList.add("hidden");toast("Task created and employee notified.");await Promise.all([loadTasks(),loadNotifications()]);}
  catch(err){toast(err.message);}
});
$("#user-form").addEventListener("submit",async e=>{
  e.preventDefault();const body=Object.fromEntries(new FormData(e.target).entries());
  try{await api("/api/users/",{method:"POST",body:JSON.stringify(body)});e.target.reset();$("#user-modal").classList.add("hidden");toast("Employee created.");await loadUsers();}
  catch(err){toast(err.message);}
});

$("#edit-task-form").addEventListener("submit",async e=>{
  e.preventDefault();const f=new FormData(e.target), body=Object.fromEntries(f.entries()), id=body.id;delete body.id;
  body.assigned_to=Number(body.assigned_to);if(!body.due_date)body.due_date=null;
  try{await api(`/api/tasks/${id}/`,{method:"PATCH",body:JSON.stringify(body)});$("#edit-task-modal").classList.add("hidden");toast("Task updated.");await loadTasks();}
  catch(err){toast(err.message);}
});
$("#edit-user-form").addEventListener("submit",async e=>{
  e.preventDefault();const f=new FormData(e.target), body=Object.fromEntries(f.entries()), id=body.id;delete body.id;
  try{await api(`/api/users/${id}/`,{method:"PATCH",body:JSON.stringify(body)});$("#edit-user-modal").classList.add("hidden");toast("Employee updated.");await loadUsers();}
  catch(err){toast(err.message);}
});
init();
