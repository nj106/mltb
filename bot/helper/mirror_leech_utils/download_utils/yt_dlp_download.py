from logging import getLogger
from os import path as ospath, listdir
from re import search as re_search, sub as re_sub
from secrets import token_urlsafe
from yt_dlp import YoutubeDL, DownloadError


from .... import task_dict_lock, task_dict
from ...ext_utils.bot_utils import sync_to_async, async_to_sync
from ...ext_utils.task_manager import check_running_tasks, stop_duplicate_check
from ...mirror_leech_utils.status_utils.queue_status import QueueStatus
from ...telegram_helper.message_utils import send_status_message
from ..status_utils.yt_dlp_status import YtDlpStatus

LOGGER = getLogger(__name__)


class MyLogger:
    def __init__(self, obj, listener):
        self._obj = obj
        self._listener = listener

    def debug(self, msg):
        # Hack to fix changing extension
        if not self._obj.is_playlist:
            if match := re_search(
                r".Merger..Merging formats into..(.*?).$", msg
            ) or re_search(r".ExtractAudio..Destination..(.*?)$", msg):
                LOGGER.info(msg)
                newname = match.group(1)
                newname = newname.rsplit("/", 1)[-1]
                self._listener.name = newname

    @staticmethod
    def warning(msg):
        LOGGER.warning(msg)

    @staticmethod
    def error(msg):
        if msg != "ERROR: Cancelling...":
            LOGGER.error(msg)


class YoutubeDLHelper:
    def __init__(self, listener):
        self._last_downloaded = 0
        self._progress = 0
        self._downloaded_bytes = 0
        self._download_speed = 0
        self._eta = "-"
        self._listener = listener
        self._gid = ""
        self._ext = ""
        self.is_playlist = False
        self.keep_thumb = False
        self.opts = {
            "progress_hooks": [self._on_download_progress],
            "logger": MyLogger(self, self._listener),
            "usenetrc": True,
            "cookiefile": "cookies.txt",
            "allow_multiple_video_streams": True,
            "allow_multiple_audio_streams": True,
            "noprogress": True,
            "allow_playlist_files": True,
            "overwrites": True,
            "writethumbnail": True,
            "trim_file_name": 220,
            "fragment_retries": 10,
            "retries": 10,
            "retry_sleep_functions": {
                "http": lambda n: 3,
                "fragment": lambda n: 3,
                "file_access": lambda n: 3,
                "extractor": lambda n: 3,
            },
        }

    @property
    def download_speed(self):
        return self._download_speed

    @property
    def downloaded_bytes(self):
        return self._downloaded_bytes

    @property
    def size(self):
        return self._listener.size

    @property
    def progress(self):
        return self._progress

    @property
    def eta(self):
        return self._eta

    def _on_download_progress(self, d):
        if self._listener.is_cancelled:
            raise ValueError("Cancelling...")
        if d["status"] == "finished":
            if self.is_playlist:
                self._last_downloaded = 0
        elif d["status"] == "downloading":
            self._download_speed = d["speed"] or 0
            if self.is_playlist:
                downloadedBytes = d["downloaded_bytes"] or 0
                chunk_size = downloadedBytes - self._last_downloaded
                self._last_downloaded = downloadedBytes
                self._downloaded_bytes += chunk_size
            else:
                if d.get("total_bytes"):
                    self._listener.size = d["total_bytes"] or 0
                elif d.get("total_bytes_estimate"):
                    self._listener.size = d["total_bytes_estimate"] or 0
                self._downloaded_bytes = d["downloaded_bytes"] or 0
                self._eta = d.get("eta", "-") or "-"
            try:
                self._progress = (self._downloaded_bytes / self._listener.size) * 100
            except:
                pass

    async def _on_download_start(self, from_queue=False):
        async with task_dict_lock:
            task_dict[self._listener.mid] = YtDlpStatus(self._listener, self, self._gid)
        if not from_queue:
            await self._listener.on_download_start()
            if self._listener.multi <= 1 and not self._listener.is_rss:
                await send_status_message(self._listener.message)

    def _on_download_error(self, error):
        self._listener.is_cancelled = True
        async_to_sync(self._listener.on_download_error, error)

    def _extract_meta_data(self):
        if self._listener.link.startswith(("rtmp", "mms", "rstp", "rtmps")):
            self.opts["external_downloader"] = "ffmpeg"
        with YoutubeDL(self.opts) as ydl:
            try:
                result = ydl.extract_info(self._listener.link, download=False)
                if result is None:
                    raise ValueError("Info result is None")
            except Exception as e:
                return self._on_download_error(str(e))
            if "entries" in result:
                for entry in result["entries"]:
                    if not entry:
                        continue
                    elif "filesize_approx" in entry:
                        self._listener.size += entry.get("filesize_approx", 0) or 0
                    elif "filesize" in entry:
                        self._listener.size += entry.get("filesize", 0) or 0
                    if not self._listener.name:
                        outtmpl_ = "%(series,playlist_title,channel)s%(season_number& |)s%(season_number&S|)s%(season_number|)02d.%(ext)s"
                        self._listener.name, ext = ospath.splitext(
                            ydl.prepare_filename(entry, outtmpl=outtmpl_)
                        )
                        if not self._ext:
                            self._ext = ext
            else:
                outtmpl_ = "%(title,fulltitle,alt_title)s.%(ext)s"
                realName = ydl.prepare_filename(result, outtmpl=outtmpl_)
                # Hark patch: X/Twitter title is "uploader - text"; keep post text only
                _up = result.get("uploader") or ""
                if result.get("extractor_key") == "Twitter" and _up and ospath.basename(realName).startswith(f"{_up} - "):
                    realName = ospath.join(ospath.dirname(realName), ospath.basename(realName)[len(_up) + 3:])
                # With-text sync (2026-10-29): Twitter-only; clean text, use description if title unusable
                if result.get("extractor_key") == "Twitter":
                    _bn = ospath.basename(realName)
                    _stem, _ext2 = ospath.splitext(_bn)
                    _stem = re_sub(r'https?://\S+', '', _stem)
                    _stem = re_sub(r'\s+', ' ', _stem).strip()
                    _stem = _stem.replace('/', '_').replace('\\', '_')
                    if _stem and not _stem.isdigit() and not _stem.startswith("Video by "):
                        realName = ospath.join(ospath.dirname(realName), f"{_stem}{_ext2}")
                    else:
                        _desc = (result.get("description") or "").replace("\n", " ")
                        _desc = re_sub(r'https?://\S+', '', _desc)
                        _desc = re_sub(r'\s+', ' ', _desc).strip()
                        if _up and _desc.startswith(f"{_up} - "):
                            _desc = _desc[len(_up) + 3:]
                        _desc = _desc.replace('/', '_').replace('\\', '_').strip()
                        if _desc and not _desc.isdigit() and not _desc.startswith("Video by "):
                            realName = ospath.join(ospath.dirname(realName), f"{_desc}{_ext2}")
                        else:
                            _up2b = result.get("uploader") or "unknown"
                            _dateb = result.get("upload_date") or ""
                            _tidb = result.get("id") or ""
                            _fbb = f"{_up2b}_{_dateb}_{_tidb}" if _dateb else f"{_up2b}_{_tidb}"
                            realName = ospath.join(ospath.dirname(realName), f"{_fbb}{_ext2}")
                # Naming rule (2026-12-04): title + description.
                # Clean both; generic titles ("Video by X" / "Photo by X")
                # keep only the author part. Combine with " - " when the
                # description adds information; fall back to
                # uploader + date + id when neither is usable.
                def _clean_txt(_t):
                    _t = (_t or "").replace("\n", " ")
                    _t = re_sub(r'https?://\S+', '', _t)
                    _t = re_sub(r'\s+', ' ', _t).strip()
                    return _t.replace('/', '_').replace('\\', '_').strip()
                _ext3 = ospath.splitext(realName)[1]
                _title3 = _clean_txt(ospath.splitext(ospath.basename(realName))[0])
                _gm = re_search(r"^(?:Video|Photo) by (.+)$", _title3)
                if _gm:
                    _title3 = _gm.group(1).strip()
                if not _title3 or _title3.isdigit():
                    _title3 = ""
                _desc3 = _clean_txt((result.get("description") or "").split("\n")[0])[:120].strip()
                if _desc3 and (_desc3.isdigit() or re_search(r"^(Video|Photo) by .+", _desc3)):
                    _desc3 = ""
                if _title3 and _desc3 and _desc3 not in _title3 and _title3 not in _desc3:
                    _name3 = f"{_title3} - {_desc3}"
                elif _title3 and _desc3:
                    _name3 = _title3 if len(_title3) >= len(_desc3) else _desc3
                elif _title3:
                    _name3 = _title3
                elif _desc3:
                    _name3 = _desc3
                else:
                    _up2 = result.get("uploader") or "unknown"
                    _date = result.get("upload_date") or ""
                    _tid = result.get("id") or ""
                    _name3 = f"{_up2}_{_date}_{_tid}" if _date else f"{_up2}_{_tid}"
                realName = ospath.join(ospath.dirname(realName), f"{_name3}{_ext3}")
                self._video_id = result.get("id") or ""
                ext = ospath.splitext(realName)[-1]
                self._listener.name = (
                    f"{self._listener.name}{ext}" if self._listener.name else realName
                )
                if not self._ext:
                    self._ext = ext

    def _download(self, path):
        try:
            with YoutubeDL(self.opts) as ydl:
                try:
                    ydl.download([self._listener.link])
                except DownloadError as e:
                    if not self._listener.is_cancelled:
                        self._on_download_error(str(e))
                    return
            if self.is_playlist and (
                not ospath.exists(path) or len(listdir(path)) == 0
            ):
                self._on_download_error(
                    "No video available to download from this playlist. Check logs for more details"
                )
                return
            if self._listener.is_cancelled:
                return
            async_to_sync(self._listener.on_download_complete)
        except:
            pass
        return

    async def add_download(self, path, qual, playlist, options):
        if playlist:
            self.opts["ignoreerrors"] = True
            self.is_playlist = True

        self._gid = token_urlsafe(10)

        await self._on_download_start()

        self.opts["postprocessors"] = [
            {
                "add_chapters": True,
                "add_infojson": "if_exists",
                "add_metadata": True,
                "key": "FFmpegMetadata",
            }
        ]

        if qual.startswith("ba/b-"):
            audio_info = qual.split("-")
            qual = audio_info[0]
            audio_format = audio_info[1]
            rate = audio_info[2]
            self.opts["postprocessors"].append(
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": audio_format,
                    "preferredquality": rate,
                }
            )
            if audio_format == "vorbis":
                self._ext = ".ogg"
            elif audio_format == "alac":
                self._ext = ".m4a"
            else:
                self._ext = f".{audio_format}"

        if not self._listener.is_leech or self._listener.thumbnail_layout:
            self.opts["writethumbnail"] = False

        if options:
            self._set_options(options)

        self.opts["format"] = qual

        await sync_to_async(self._extract_meta_data)
        if self._listener.is_cancelled:
            return

        base_name, ext = ospath.splitext(self._listener.name)
        if not self.is_playlist and ospath.exists(f"{path}/{self._listener.name}"):
            _vid = getattr(self, "_video_id", "") or ""
            if _vid and not base_name.endswith(f"_{_vid}"):
                self._listener.name = f"{base_name}_{_vid}{ext}"
                base_name, ext = ospath.splitext(self._listener.name)
        trim_name = self._listener.name if self.is_playlist else base_name
        if len(trim_name.encode()) > 200:
            def _trim_bytes(s, n=200):
                while len(s.encode()) > n:
                    s = s[:-1]
                return s
            self._listener.name = (
                _trim_bytes(self._listener.name)
                if self.is_playlist
                else f"{_trim_bytes(base_name)}{ext}"
            )
            base_name = ospath.splitext(self._listener.name)[0]

        start_path = path if self.keep_thumb else f"{path}/yt-dlp-thumb"
        if self.is_playlist:
            self.opts["outtmpl"] = {
                "default": f"{path}/{self._listener.name}/%(playlist_index)03d - %(title,fulltitle,alt_title)s.%(ext)s",
                "thumbnail": f"{start_path}/%(playlist_index)03d - %(title,fulltitle,alt_title)s.%(ext)s",
            }
        elif "download_ranges" in options:
            self.opts["outtmpl"] = {
                "default": f"{path}/{base_name}/%(section_number|)s%(section_number&.|)s%(section_title|)s%(section_title&-|)s%(title,fulltitle,alt_title)s %(section_start)s to %(section_end)s.%(ext)s",
                "thumbnail": f"{start_path}/%(section_number|)s%(section_number&.|)s%(section_title|)s%(section_title&-|)s%(title,fulltitle,alt_title)s %(section_start)s to %(section_end)s.%(ext)s",
            }
        elif any(
            key in options
            for key in [
                "writedescription",
                "writeinfojson",
                "writeannotations",
                "writedesktoplink",
                "writewebloclink",
                "writelink",
                "writeurllink",
                "writesubtitles",
                "write_all_thumbnails",
            ]
        ):
            self.opts["outtmpl"] = {
                "default": f"{path}/{base_name}/{self._listener.name}",
                "thumbnail": f"{start_path}/{base_name}.%(ext)s",
            }
        else:
            self.opts["outtmpl"] = {
                "default": f"{path}/{self._listener.name}",
                "thumbnail": f"{start_path}/{base_name}.%(ext)s",
            }

        if qual.startswith("ba/b"):
            self._listener.name = f"{base_name}{self._ext}"

        if self.opts["writethumbnail"]:
            self.opts["postprocessors"].append(
                {
                    "format": "jpg",
                    "key": "FFmpegThumbnailsConvertor",
                    "when": "before_dl",
                }
            )
        if self._ext in [
            ".mp3",
            ".mkv",
            ".mka",
            ".ogg",
            ".opus",
            ".flac",
            ".m4a",
            ".mp4",
            ".mov",
            ".m4v",
        ]:
            self.opts["postprocessors"].append(
                {
                    "already_have_thumbnail": self.opts["writethumbnail"],
                    "key": "EmbedThumbnail",
                }
            )

        msg, button = await stop_duplicate_check(self._listener)
        if msg:
            await self._listener.on_download_error(msg, button)
            return

        add_to_queue, event = await check_running_tasks(self._listener)
        if add_to_queue:
            LOGGER.info(f"Added to Queue/Download: {self._listener.name}")
            async with task_dict_lock:
                task_dict[self._listener.mid] = QueueStatus(
                    self._listener, self._gid, "dl"
                )
            await event.wait()
            if self._listener.is_cancelled:
                return
            LOGGER.info(f"Start Queued Download from YT_DLP: {self._listener.name}")
            await self._on_download_start(True)

        if not add_to_queue:
            LOGGER.info(f"Download with YT_DLP: {self._listener.name}")

        await sync_to_async(self._download, path)

    async def cancel_task(self):
        self._listener.is_cancelled = True
        LOGGER.info(f"Cancelling Download: {self._listener.name}")
        await self._listener.on_download_error("Stopped by User!")

    def _set_options(self, options):
        for key, value in options.items():
            if key == "postprocessors":
                if isinstance(value, list):
                    self.opts[key].extend(tuple(value))
                elif isinstance(value, dict):
                    self.opts[key].append(value)
            elif key == "download_ranges":
                if isinstance(value, list):
                    self.opts[key] = lambda info, ytdl: value
            else:
                if key == "writethumbnail" and value is True:
                    self.keep_thumb = True
                self.opts[key] = value
