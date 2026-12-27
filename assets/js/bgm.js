/** 背景音乐：World Beyond - THE LAST LINE OF DEFENCE（需本地 assets/audio 文件） */
const BGM_SRC = "assets/audio/the-last-line-of-defence.mp3";
const BGM_STORAGE_KEY = "mo-unit-catalog-bgm";
const DEFAULT_VOLUME = 0.42;

function loadBgmSettings() {
  try {
    return JSON.parse(localStorage.getItem(BGM_STORAGE_KEY) || "{}");
  } catch {
    return {};
  }
}

function saveBgmSettings(partial) {
  const next = { ...loadBgmSettings(), ...partial };
  localStorage.setItem(BGM_STORAGE_KEY, JSON.stringify(next));
}

function syncBgmButton(btn, playing) {
  btn.classList.toggle("is-playing", playing);
  btn.setAttribute("aria-pressed", playing ? "true" : "false");
  btn.title = playing
    ? "暂停：THE LAST LINE OF DEFENCE · World Beyond"
    : "播放：THE LAST LINE OF DEFENCE · World Beyond";
}

export function initBgm() {
  const audio = document.getElementById("bgm-audio");
  const btn = document.getElementById("bgm-toggle");
  const vol = document.getElementById("bgm-volume");
  if (!audio || !btn || !vol) return;

  audio.src = BGM_SRC;
  audio.loop = true;
  audio.preload = "auto";

  const saved = loadBgmSettings();
  const volume = typeof saved.volume === "number" ? saved.volume : DEFAULT_VOLUME;
  audio.volume = Math.min(1, Math.max(0, volume));
  vol.value = String(Math.round(audio.volume * 100));

  let playing = false;

  const setPlaying = async (next) => {
    if (next) {
      try {
        await audio.play();
        playing = true;
        saveBgmSettings({ playing: true });
      } catch {
        playing = false;
        saveBgmSettings({ playing: false });
      }
    } else {
      audio.pause();
      playing = false;
      saveBgmSettings({ playing: false });
    }
    syncBgmButton(btn, playing);
  };

  btn.addEventListener("click", () => {
    void setPlaying(!playing);
  });

  vol.addEventListener("input", () => {
    const v = Number(vol.value) / 100;
    audio.volume = v;
    saveBgmSettings({ volume: v });
  });

  audio.addEventListener("ended", () => {
    playing = false;
    syncBgmButton(btn, false);
  });

  syncBgmButton(btn, false);

  if (saved.playing) {
    btn.classList.add("bgm-toggle--hint");
    btn.addEventListener(
      "click",
      () => btn.classList.remove("bgm-toggle--hint"),
      { once: true }
    );
  }
}