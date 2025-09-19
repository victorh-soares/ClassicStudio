document.addEventListener("DOMContentLoaded", async () => {
  const appContent = document.getElementById("app-content");
  const playerContainer = document.getElementById("player-container");
  const navItems = document.querySelectorAll(".bottom-nav .nav-item");
  const audioPlayer = document.getElementById("audio-player");

  let currentTrackIndex = 0;
  let tracks = [];
  let isPlayerInitialized = false;

  const renderPlayer = (track) => {
    if (isPlayerInitialized) {
      document.getElementById("track-title").textContent = track.title;
      document.getElementById("track-artist").textContent = track.artist;
      document.getElementById("track-cover").src = track.cover;
      return;
    }

    const playerHtml = `
      <div class="sticky-player">
        <div class="player-details">
          <img id="track-cover" src="${track.cover}" alt="Capa da Música" class="cover-image" />
          <div class="track-info">
            <h3 id="track-title">${track.title}</h3>
            <p id="track-artist">${track.artist}</p>
          </div>
        </div>
        <div class="player-controls">
          <button id="play-pause-btn" class="control-btn play">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
          </button>
          <button id="next-btn" class="control-btn next">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M6 18l8.5-6L6 6v12zM16 6v12h2V6h-2z"/></svg>
          </button>
        </div>
      </div>
    `;
    playerContainer.innerHTML = playerHtml;
    isPlayerInitialized = true;

    const playPauseBtn = document.getElementById("play-pause-btn");
    const nextBtn = document.getElementById("next-btn");

    playPauseBtn.addEventListener("click", () => {
      if (audioPlayer.paused) {
        audioPlayer.play();
        playPauseBtn.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>`;
      } else {
        audioPlayer.pause();
        playPauseBtn.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>`;
      }
    });

    audioPlayer.addEventListener("play", () => {
      playPauseBtn.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>`;
    });

    audioPlayer.addEventListener("pause", () => {
      playPauseBtn.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>`;
    });

    nextBtn.addEventListener("click", () => {
      currentTrackIndex = (currentTrackIndex + 1) % tracks.length;
      loadAndPlayTrack(tracks[currentTrackIndex]);
    });
  };

  const loadAndPlayTrack = (track) => {
    audioPlayer.src = track.file;
    audioPlayer.play();
    renderPlayer(track);
  };

  const fetchMusicData = async () => {
    try {
      const response = await fetch("/api/tracks");
      const data = await response.json();
      tracks = data.tracks;
      renderLibrary();
    } catch (error) {
      console.error("Erro ao buscar dados da API:", error);
      appContent.innerHTML = `<p style="text-align:center; color:#fff;">Não foi possível carregar as músicas.</p>`;
    }
  };

  const renderHome = () => {
    appContent.innerHTML = `
      <section class="vertical-list-section">
        <div class="album-details">
          <img id="main-album-cover" src="./assets/classic-fundo.png" alt="Capa do Álbum" class="album-cover-main" />
          <div class="album-info">
            <h2 id="main-album-title">Guitarra e Voz</h2>
          </div>
        </div>
        <a href="#biblioteca" class="album-card-link">Nossa Play</a>
      </section>
    `;
    document
      .querySelector(".album-card-link")
      .addEventListener("click", (e) => {
        e.preventDefault();
        history.pushState(null, "", e.target.href);
        renderPage("biblioteca");
      });
  };

  const renderLibrary = () => {
    appContent.innerHTML = `
      <section class="vertical-list-section">
        <h2>Músicas</h2>
        <div class="list-container vertical-list"></div>
      </section>
    `;
    const trackListContainer = appContent.querySelector(".vertical-list");
    tracks.forEach((track, index) => {
      const trackItem = document.createElement("div");
      trackItem.classList.add("list-item");
      trackItem.innerHTML = `
        <img src="${track.cover}" alt="${track.title}" class="cover-image" />
        <div class="item-info">
          <p class="item-title">${track.title}</p>
          <p class="item-artist">${track.artist}</p>
        </div>
      `;
      trackItem.addEventListener("click", () => {
        currentTrackIndex = index;
        loadAndPlayTrack(tracks[currentTrackIndex]);
      });
      trackListContainer.appendChild(trackItem);
    });
  };

  const renderBuscar = () => {
    appContent.innerHTML = `
      <section class="bio-section">
        <h2>Sobre o Projeto</h2>
        <p>Este projeto foi desenvolvido como um portfólio de uma banda, com foco em demonstrar uma experiência de usuário fluida e responsiva, típica de aplicações de streaming de música.</p>
        <p>A arquitetura utiliza Python com o framework Flask para o back-end e um SPA (Single-Page Application) no front-end, garantindo navegação instantânea sem recarregar a página.</p>
        <p>O back-end é responsável por gerenciar os arquivos de áudio, salvando-os em um banco de dados persistente, enquanto o front-end, construído com HTML, CSS e JavaScript, exibe dinamicamente o conteúdo e controla o player de música de forma contínua.</p>
      </section>
    `;
  };

  const renderPage = (page) => {
    document.querySelector(".nav-item.active")?.classList.remove("active");
    document.querySelector(`[data-page="${page}"]`)?.classList.add("active");

    switch (page) {
      case "home":
        renderHome();
        break;
      case "biblioteca":
        if (tracks.length === 0) {
          fetchMusicData();
        } else {
          renderLibrary();
        }
        break;
      case "buscar":
        renderBuscar();
        break;
      default:
        renderHome();
        break;
    }
  };

  navItems.forEach((item) => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      const page = e.currentTarget.dataset.page;
      history.pushState(null, "", e.currentTarget.href);
      renderPage(page);
    });
  });

  const handleInitialLoad = () => {
    const hash = window.location.hash.substring(1);
    if (hash) {
      renderPage(hash);
    } else {
      renderPage("home");
    }
  };

  handleInitialLoad();
});
