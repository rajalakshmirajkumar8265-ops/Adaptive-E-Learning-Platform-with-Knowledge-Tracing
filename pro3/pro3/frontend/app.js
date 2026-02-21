const apiBase = "";
let currentItemId = null;

const $ = (id) => document.getElementById(id);

const renderMastery = (masteryList) => {
  if (!masteryList.length) {
    $("mastery-output").textContent = "No mastery data yet.";
    return;
  }
  const lines = masteryList.map(
    (m) => `Skill ${m.skill_id}: ${(m.p_mastery * 100).toFixed(1)}%`
  );
  $("mastery-output").textContent = lines.join(" | ");
};

const fetchJson = async (url, options) => {
  const response = await fetch(`${apiBase}${url}`, options);
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    throw new Error(detail.detail || "Request failed");
  }
  return response.json();
};

$("create-learner").addEventListener("click", async () => {
  const name = $("learner-name").value.trim();
  const email = $("learner-email").value.trim();
  if (!name || !email) {
    $("created-learner").textContent = "Name and email required.";
    return;
  }

  try {
    const learner = await fetchJson("/api/learners", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email }),
    });
    $("learner-id").value = learner.id;
    $("created-learner").textContent = `Created learner #${learner.id}`;
  } catch (error) {
    $("created-learner").textContent = error.message;
  }
});

$("load-mastery").addEventListener("click", async () => {
  const learnerId = $("learner-id").value;
  if (!learnerId) {
    $("mastery-output").textContent = "Enter a learner ID.";
    return;
  }
  try {
    const mastery = await fetchJson(`/api/learners/${learnerId}/mastery`);
    renderMastery(mastery);
  } catch (error) {
    $("mastery-output").textContent = error.message;
  }
});

$("get-recommendation").addEventListener("click", async () => {
  const learnerId = $("learner-id").value;
  const courseId = $("course-id").value;
  if (!learnerId) {
    $("recommendation").innerHTML = "<p class='muted'>Enter a learner ID.</p>";
    return;
  }
  const query = courseId ? `?course_id=${courseId}` : "";
  try {
    const rec = await fetchJson(
      `/api/learners/${learnerId}/recommendations${query}`
    );
    currentItemId = rec.item_id;
    $("recommendation").innerHTML = `
      <h3>Recommended Item</h3>
      <p><strong>Prompt:</strong> ${rec.prompt}</p>
      <p class="muted">Reason: ${rec.reason}</p>
      <p class="pill">Difficulty: ${rec.difficulty.toFixed(2)}</p>
    `;
  } catch (error) {
    $("recommendation").innerHTML = `<p class='muted'>${error.message}</p>`;
  }
});

$("submit-response").addEventListener("click", async () => {
  const learnerId = Number($("learner-id").value);
  if (!learnerId || !currentItemId) {
    $("response-status").textContent =
      "Select a learner and get a recommendation first.";
    return;
  }

  const payload = {
    learner_id: learnerId,
    item_id: currentItemId,
    correct: $("response-correct").value === "true",
    time_ms: Number($("response-time").value),
    attempts: Number($("response-attempts").value),
    hint_used: $("response-hint").value === "true",
  };

  try {
    const mastery = await fetchJson("/api/attempts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    $("response-status").textContent =
      `Updated mastery for skill ${mastery.skill_id}: ` +
      `${(mastery.p_mastery * 100).toFixed(1)}%`;
    const masteryList = await fetchJson(`/api/learners/${learnerId}/mastery`);
    renderMastery(masteryList);
  } catch (error) {
    $("response-status").textContent = error.message;
  }
});
