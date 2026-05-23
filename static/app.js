const form = document.getElementById("generate-form");
const submitBtn = document.getElementById("submit-btn");
const btnText = submitBtn.querySelector(".btn-text");
const placeholder = document.getElementById("placeholder");
const resultBox = document.getElementById("result");
const copyAllBtn = document.getElementById("copy-all-btn");
const previewSubtitle = document.getElementById("preview-subtitle");
const toastEl = document.getElementById("toast");

let lastData = null;

function showToast(message) {
  toastEl.textContent = message;
  toastEl.classList.add("show");
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => toastEl.classList.remove("show"), 2200);
}

function initChips() {
  document.querySelectorAll(".chips").forEach((group) => {
    const targetId = group.dataset.target;
    const hidden = document.getElementById(targetId);

    group.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        group.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
        chip.classList.add("active");
        hidden.value = chip.dataset.value;
      });
    });
  });
}

function renderTitles(titles) {
  const list = document.getElementById("titles");
  list.innerHTML = "";
  titles.forEach((title, i) => {
    const li = document.createElement("li");
    li.dataset.index = i + 1;
    li.textContent = title;
    list.appendChild(li);
  });
}

function renderHashtags(tags) {
  const container = document.getElementById("hashtags");
  container.innerHTML = "";
  tags.forEach((tag) => {
    const span = document.createElement("span");
    span.className = "tag-pill";
    span.textContent = tag.startsWith("#") ? tag : `#${tag}`;
    container.appendChild(span);
  });
}

function setText(id, text) {
  const el = document.getElementById(id);
  if (el) el.textContent = text;
}

function buildFullText(data) {
  const tags = data.hashtags.map((t) => (t.startsWith("#") ? t : `#${t}`)).join(" ");
  return [
    "【标题建议】",
    ...data.titles.map((t, i) => `${i + 1}. ${t}`),
    "",
    "【黄金3秒钩子】",
    data.hook,
    "",
    "【口播正文】",
    data.body,
    "",
    "【结尾引导】",
    data.cta,
    "",
    "【话题标签】",
    tags,
    "",
    "【拍摄节奏提示】",
    data.tips,
  ].join("\n");
}

function getSectionText(section) {
  if (!lastData) return "";
  switch (section) {
    case "titles":
      return lastData.titles.map((t, i) => `${i + 1}. ${t}`).join("\n");
    case "hook":
      return lastData.hook;
    case "body":
      return lastData.body;
    case "cta":
      return lastData.cta;
    case "hashtags":
      return lastData.hashtags.map((t) => (t.startsWith("#") ? t : `#${t}`)).join(" ");
    default:
      return "";
  }
}

async function copyText(text) {
  await navigator.clipboard.writeText(text);
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  submitBtn.disabled = true;
  btnText.textContent = "生成中…";

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) throw new Error("生成失败");

    const data = await res.json();
    lastData = data;

    renderTitles(data.titles);
    setText("hook", data.hook);
    setText("body", data.body);
    setText("cta", data.cta);
    renderHashtags(data.hashtags);
    setText("tips", data.tips);

    placeholder.hidden = true;
    resultBox.hidden = false;
    copyAllBtn.hidden = false;
    previewSubtitle.textContent = `已为「${payload.topic}」生成脚本 · ${payload.platform}`;

    resultBox.dataset.fullText = buildFullText(data);
    showToast("文案已生成 ✨");
  } catch {
    showToast("生成失败，请稍后重试");
  } finally {
    submitBtn.disabled = false;
    btnText.textContent = "开始生成";
  }
});

copyAllBtn.addEventListener("click", async () => {
  const text = resultBox.dataset.fullText;
  if (!text) return;
  try {
    await copyText(text);
    showToast("已复制全部文案");
  } catch {
    showToast("复制失败，请手动选择复制");
  }
});

document.querySelectorAll(".btn-copy").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const section = btn.dataset.section;
    const text = getSectionText(section);
    if (!text) return;
    try {
      await copyText(text);
      showToast("已复制");
    } catch {
      showToast("复制失败");
    }
  });
});

initChips();
