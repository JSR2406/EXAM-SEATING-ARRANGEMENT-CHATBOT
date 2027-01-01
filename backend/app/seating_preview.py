"""Accessible synthetic review form; no browser secret or server-side storage."""
import secrets
from fastapi.responses import HTMLResponse

def preview_page() -> HTMLResponse:
    nonce=secrets.token_urlsafe(24)
    html="""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Provisional seating reviewer preview</title>
<main>
<h1>Provisional exam seating allocation</h1>
<p>Private synthetic fixture review only. Never enter real student IDs or names. No exam policy, adjacency, publication, attendance or scheduling is implied.</p>
<p>Optional group separation is a maximum number of participants with the same non-empty group per room. Leave it null to disable.</p>
<form id="fixture">
<label for="input">Synthetic allocation JSON (participant IDs, room IDs and capacities)</label>
<br><textarea id="input" rows="15" cols="60" required maxlength="32768">{
  "source": "synthetic_fixture",
  "participants": [
    {"participant_id": "fixture-1", "group": "A"},
    {"participant_id": "fixture-2", "group": "A"},
    {"participant_id": "fixture-3", "group": "B"}
  ],
  "rooms": [
    {"room_id": "room-1", "capacity": 2},
    {"room_id": "room-2", "capacity": 1}
  ],
  "max_per_group_per_room": 1
}</textarea>
<br><button type="submit" id="submit">Preview allocation</button>
</form>
<p id="status" role="status" aria-live="polite"></p>
<h2>Room summary</h2>
<table><thead><tr><th scope="col">Room</th><th scope="col">Capacity</th><th scope="col">Assigned</th><th scope="col">Available</th></tr></thead><tbody id="rooms"></tbody></table>
<h2>Assigned participants</h2>
<table><thead><tr><th scope="col">Participant</th><th scope="col">Group</th><th scope="col">Room</th><th scope="col">Seat</th></tr></thead><tbody id="assignments"></tbody></table>
<h2>Unassigned participants</h2>
<table><thead><tr><th scope="col">Participant</th><th scope="col">Group</th><th scope="col">Reason</th></tr></thead><tbody id="unassigned"></tbody></table>
</main>
<script nonce="NONCE">
const form=document.getElementById('fixture');
const status=document.getElementById('status');
const submit=document.getElementById('submit');
function fill(id, rows, keys){
  const body=document.getElementById(id);
  body.replaceChildren();
  for(const row of rows){
    const tr=document.createElement('tr');
    for(const key of keys){
      const td=document.createElement('td');
      td.textContent=row[key] ?? '—';
      tr.append(td);
    }
    body.append(tr);
  }
}
form.addEventListener('submit', async event=>{
  event.preventDefault();
  submit.disabled=true;
  status.textContent='Preparing synthetic preview…';
  for(const id of ['rooms','assignments','unassigned']) document.getElementById(id).replaceChildren();
  try {
    const payload=JSON.parse(document.getElementById('input').value);
    const response=await fetch('/api/v1/seating/allocate',{method:'POST',
      headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload), cache:'no-store'});
    if(!response.ok) {
      status.textContent=response.status===401||response.status===503
        ? 'Private reviewer access unavailable. Use the configured reviewer proxy.'
        : 'Invalid or oversized synthetic fixture. Check IDs, capacities, duplicates and constraints.';
      return;
    }
    const result=await response.json();
    status.textContent='Assigned '+result.assigned+' of '+result.requested+'; unassigned '+result.unassigned_count+'. Review only.';
    fill('rooms',result.room_summary,['room_id','capacity','assigned','available']);
    fill('assignments',result.assignments,['participant_id','group','room_id','seat_number']);
    fill('unassigned',result.unassigned,['participant_id','group','reason']);
  } catch {
    status.textContent='Could not create preview. Check the JSON and private connection.';
  } finally { submit.disabled=false; }
});
</script>
</html>""".replace("NONCE",nonce)
    return HTMLResponse(html,headers={
        "Cache-Control":"no-store",
        "Content-Security-Policy":f"default-src 'none'; script-src 'nonce-{nonce}'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        "X-Content-Type-Options":"nosniff",
        "Referrer-Policy":"no-referrer",
    })
