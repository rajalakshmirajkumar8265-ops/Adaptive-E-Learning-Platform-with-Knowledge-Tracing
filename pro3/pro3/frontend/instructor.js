const apiBase = "";
const $ = (id) => document.getElementById(id);

const fetchJson = async (url, options) => {
  const response = await fetch(`${apiBase}${url}`, options);
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    throw new Error(detail.detail || "Request failed");
  }
  return response.json();
};

$("save-policy").addEventListener("click", async () => {
  const payload = {
    course_id: Number($("policy-course").value),
    mastery_threshold: Number($("policy-threshold").value),
    allow_skip: $("policy-skip").value === "true",
  };

  try {
    const policy = await fetchJson("/api/policies", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    $("policy-status").textContent =
      `Saved policy for course ${policy.course_id} ` +
      `(threshold ${policy.mastery_threshold.toFixed(2)}).`;
  } catch (error) {
    $("policy-status").textContent = error.message;
  }
});

$("load-overview").addEventListener("click", async () => {
  try {
    const overview = await fetchJson("/api/analytics/overview");
    $("overview").innerHTML = `
      <p>Total learners: ${overview.total_learners}</p>
      <p>Total attempts: ${overview.total_attempts}</p>
      <p>Average mastery: ${(overview.avg_mastery * 100).toFixed(1)}%</p>
      <p>Accuracy rate: ${(overview.accuracy_rate * 100).toFixed(1)}%</p>
    `;
  } catch (error) {
    $("overview").textContent = error.message;
  }
});

$("load-skill").addEventListener("click", async () => {
  const skillId = $("skill-id").value;
  if (!skillId) {
    $("skill-analytics").textContent = "Enter a skill ID.";
    return;
  }
  try {
    const skill = await fetchJson(`/api/analytics/skill/${skillId}`);
    $("skill-analytics").innerHTML = `
      <p>Skill ${skill.skill_id}</p>
      <p>Average mastery: ${(skill.avg_mastery * 100).toFixed(1)}%</p>
      <p>Attempts: ${skill.attempts}</p>
      <p>Accuracy: ${(skill.accuracy_rate * 100).toFixed(1)}%</p>
    `;
  } catch (error) {
    $("skill-analytics").textContent = error.message;
  }
});

$("load-item").addEventListener("click", async () => {
  const itemId = $("item-id").value;
  if (!itemId) {
    $("item-analytics").textContent = "Enter an item ID.";
    return;
  }
  try {
    const item = await fetchJson(`/api/analytics/item/${itemId}`);
    $("item-analytics").innerHTML = `
      <p>Item ${item.item_id}</p>
      <p>Attempts: ${item.attempts}</p>
      <p>Accuracy: ${(item.accuracy_rate * 100).toFixed(1)}%</p>
      <p>Avg time: ${item.avg_time_ms.toFixed(0)} ms</p>
    `;
  } catch (error) {
    $("item-analytics").textContent = error.message;
  }
});
