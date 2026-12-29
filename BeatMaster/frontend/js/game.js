const scoreEl = document.getElementById("score");
const comboEl = document.getElementById("combo");
const timeEl = document.getElementById("time");
const feedback = document.getElementById("feedback");
const startBtn = document.getElementById("startBtn");
const laneArea = document.getElementById("laneArea");
let score = 0, combo = 0, timeLeft = 30, hits = 0, misses = 0;
let running = false, timerId, noteId, activeNotes = [];

function updateDisplay() {
  scoreEl.textContent = score;
  comboEl.textContent = combo;
  timeEl.textContent = timeLeft;
}
function spawnNote() {
  if (!running) return;
  const lane = Math.floor(Math.random() * 4);
  const note = document.createElement("div");
  note.className = "note";
  note.dataset.lane = lane;
  note.style.left = `calc(${lane * 25}% + 3%)`;
  note.style.top = "-25px";
  laneArea.appendChild(note);
  const started = performance.now();
  const duration = 1700;
  activeNotes.push({element: note, lane, started, duration});
}
function animateNotes(now) {
  if (!running) return;
  activeNotes = activeNotes.filter(n => {
    const progress = (now - n.started) / n.duration;
    n.element.style.top = `${-25 + progress * 350}px`;
    if (progress > 1.03) {
      n.element.remove(); misses++; combo = 0; return false;
    }
    return true;
  });
  updateDisplay();
  requestAnimationFrame(animateNotes);
}
function hitLane(key) {
  if (!running) return;
  const lane = ["A","S","D","F"].indexOf(key.toUpperCase());
  const candidates = activeNotes.filter(n => n.lane === lane);
  if (!candidates.length) { combo = 0; feedback.textContent = "Miss! Try to follow the beat."; updateDisplay(); return; }
  candidates.sort((a,b) => Math.abs((a.started+a.duration*.83)-performance.now()) - Math.abs((b.started+b.duration*.83)-performance.now()));
  const note = candidates[0];
  const progress = (performance.now() - note.started) / note.duration;
  const error = Math.abs(progress - .83);
  if (error < .13) { score += 100; combo++; hits++; feedback.textContent = "PERFECT! +100"; }
  else if (error < .28) { score += 50; combo++; hits++; feedback.textContent = "GOOD! +50"; }
  else { combo = 0; misses++; feedback.textContent = "Too early or late!"; }
  note.element.remove();
  activeNotes = activeNotes.filter(n => n !== note);
  updateDisplay();
}
document.addEventListener("keydown", e => {
  if (["A","S","D","F"].includes(e.key.toUpperCase())) hitLane(e.key);
});
document.querySelectorAll(".controls button").forEach(btn => btn.addEventListener("click", () => hitLane(btn.dataset.key)));

function endGame() {
  running = false;
  clearInterval(timerId); clearInterval(noteId);
  activeNotes.forEach(n => n.element.remove());
  const total = hits + misses;
  const accuracy = total ? (hits / total) * 100 : 0;
  feedback.textContent = `Finished! Accuracy: ${accuracy.toFixed(1)}%. Saving your score...`;
  fetch("/api/save-score", {
    method: "POST", headers: {"Content-Type":"application/json"},
    body: JSON.stringify({score, accuracy, perfect: hits, good: 0, miss: misses})
  }).then(r => r.json()).then(data => {
    feedback.textContent = data.message || "Game finished.";
    startBtn.textContent = "Play again";
  }).catch(() => feedback.textContent = "Game finished, but score could not be saved. Check the server.");
}
startBtn.addEventListener("click", () => {
  if (running) return;
  score = 0; combo = 0; hits = 0; misses = 0; timeLeft = 30; running = true;
  updateDisplay(); feedback.textContent = "Go! Follow the notes.";
  startBtn.textContent = "Playing...";
  spawnNote(); noteId = setInterval(spawnNote, 850);
  requestAnimationFrame(animateNotes);
  timerId = setInterval(() => {
    timeLeft--; updateDisplay();
    if (timeLeft <= 0) endGame();
  }, 1000);
});
