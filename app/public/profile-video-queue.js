import { loadYouTubeIframeApi } from './vitriny-youtube-player.js';

const frame = document.getElementById('vc-player');
const nextLabel = document.getElementById('vc-next');
const queueData = document.getElementById('vc-video-queue');

async function attachQueue() {
  const queue = JSON.parse(queueData.textContent);
  const youtube = await loadYouTubeIframeApi();
  let position = 0;
  const player = new youtube.Player(frame, {
    events: {
      onStateChange(event) {
        if (event.target !== player || event.data !== youtube.PlayerState.ENDED) return;
        window.vcBarra?.();
        const next = queue[position];
        if (!next) return;
        position += 1;
        player.loadVideoById(next[0]);
        if (!nextLabel) return;
        const following = queue[position];
        if (!following) {
          nextLabel.textContent = '';
          return;
        }
        const title = document.createElement('strong');
        title.textContent = following[1];
        nextLabel.replaceChildren('A seguir: ', title);
      }
    }
  });
}

if (frame && queueData) attachQueue().catch(() => {});
