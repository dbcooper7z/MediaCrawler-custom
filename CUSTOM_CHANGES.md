# Custom Changes

This repository keeps the upstream MediaCrawler license and is intended only
for non-commercial learning and research.

## Xiaohongshu creator downloads

- Creator mode is the default; media download is enabled and comments are
  disabled.
- Creator crawling is capped at 10,000 notes so a normal creator homepage can
  be exhausted instead of stopping after the first page.
- Output is grouped by the creator's first successfully observed nickname:
  `data/xhs/<creator>/images`, `jsonl`, and `videos`.
- A persistent `.creator_folders.json` maps stable user IDs to folder names.
  Later nickname changes update metadata without splitting existing downloads.
- JSONL note IDs are completion markers. Previously completed notes are skipped;
  a note is written to JSONL only after all expected media downloads succeed.

## Media handling

- Names use `yyyymmdd_title_p001` for images and
  `yyyymmdd_title_v001` for videos.
- Video-note covers are not saved as regular images.
- Processed Xiaohongshu image URLs are converted to the highest-quality source
  URL currently exposed by the CDN. Files retain their detected format instead
  of being forced to `.jpg`.
- Standard video notes prefer `originVideoKey`; the highest-quality playback
  stream is used only as a fallback.
- Live Photo motion streams are extracted from `image_list[*].stream` and saved
  alongside other videos.
- Media requests send a browser user agent and referer, follow redirects, and
  retry transient failures three times.

## Local configuration

- Standard Playwright mode is enabled (`ENABLE_CDP_MODE = False`).
- `xhshow` is pinned to `0.1.9` for the tested Conda environment.
- Creator profile URLs are configured in `config/xhs_config.py`.

## Known limitations

- "Original" means the highest-quality resource exposed by Xiaohongshu's CDN,
  not necessarily the publisher's pre-upload camera file.
- Two posts from the same creator with the same date and title can produce the
  same flat filename. Such collisions should be handled before using this for
  creators who frequently reuse titles.
- The web note-detail API can expose Live Photo motion as a video-only stream.
  When no audio resource is returned, the original ambient sound available in
  the mobile app cannot be reconstructed from the downloaded stream.
- The current web API frequently omits `originVideoKey` for regular videos. In
  that case the downloader uses the highest-quality playback stream available.

## Disable XHS origin-video attempts

- Ordinary videos no longer try `originVideoKey`.
- The downloader directly selects the highest-quality playback stream.
- This avoids failed origin-video requests and reduces crawl time.
- Live Photo downloading is unchanged.

## Distinguish Live Photo filenames

- Ordinary images use `p001`, `p002`, and so on.
- Ordinary videos use `v001`, `v002`, and so on.
- Live Photo still images and motion videos share `l001`, `l002`, and so on.
- Live Photo still images remain in `images`; motion videos remain in `videos`.

