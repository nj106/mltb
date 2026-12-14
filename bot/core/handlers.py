from pyrogram.filters import command, regex, media, private
from pyrogram.handlers import MessageHandler, CallbackQueryHandler, EditedMessageHandler

from ..modules import *
from ..helper.telegram_helper.bot_commands import BotCommands
from ..helper.telegram_helper.filters import CustomFilters
from .telegram_manager import TgClient


def add_handlers():
    TgClient.bot.add_handler(
        MessageHandler(
            authorize,
            filters=command(BotCommands.AuthorizeCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            unauthorize,
            filters=command(BotCommands.UnAuthorizeCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            add_sudo,
            filters=command(BotCommands.AddSudoCommand, case_sensitive=True)
            & CustomFilters.owner,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            remove_sudo,
            filters=command(BotCommands.RmSudoCommand, case_sensitive=True)
            & CustomFilters.owner,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            send_bot_settings,
            filters=command(BotCommands.BotSetCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(
            edit_bot_settings, filters=regex("^botset") & CustomFilters.sudo
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            cancel,
            filters=command(BotCommands.CancelTaskCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            cancel_all_buttons,
            filters=command(BotCommands.CancelAllCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(cancel_all_update, filters=regex("^canall"))
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(cancel_updates, filters=regex("^cancel"))
    )
    TgClient.bot.add_handler(
        MessageHandler(
            clone_node,
            filters=command(BotCommands.CloneCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            aioexecute,
            filters=command(BotCommands.AExecCommand, case_sensitive=True)
            & CustomFilters.owner,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            execute,
            filters=command(BotCommands.ExecCommand, case_sensitive=True)
            & CustomFilters.owner,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            clear,
            filters=command(BotCommands.ClearLocalsCommand, case_sensitive=True)
            & CustomFilters.owner,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            select,
            filters=command(BotCommands.SelectCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(confirm_selection, filters=regex("^sel"))
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(remove_from_queue_callback, filters=regex("^force"))
    )
    TgClient.bot.add_handler(
        MessageHandler(
            remove_from_queue,
            filters=command(BotCommands.ForceStartCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            count_node,
            filters=command(BotCommands.CountCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            delete_file,
            filters=command(BotCommands.DeleteCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            gdrive_search,
            filters=command(BotCommands.ListCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(select_type, filters=regex("^list_types"))
    )
    TgClient.bot.add_handler(CallbackQueryHandler(arg_usage, filters=regex("^help")))
    TgClient.bot.add_handler(
        MessageHandler(
            mirror,
            filters=command(BotCommands.MirrorCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            qb_mirror,
            filters=command(BotCommands.QbMirrorCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            jd_mirror,
            filters=command(BotCommands.JdMirrorCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            nzb_mirror,
            filters=command(BotCommands.NzbMirrorCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            leech,
            filters=command(BotCommands.LeechCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            qb_leech,
            filters=command(BotCommands.QbLeechCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            jd_leech,
            filters=command(BotCommands.JdLeechCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            nzb_leech,
            filters=command(BotCommands.NzbLeechCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            get_rss_menu,
            filters=command(BotCommands.RssCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(CallbackQueryHandler(rss_listener, filters=regex("^rss")))
    TgClient.bot.add_handler(
        MessageHandler(
            run_shell,
            filters=command(BotCommands.ShellCommand, case_sensitive=True)
            & CustomFilters.owner,
        )
    )
    TgClient.bot.add_handler(
        EditedMessageHandler(
            run_shell,
            filters=command(BotCommands.ShellCommand, case_sensitive=True)
            & CustomFilters.owner,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            start, filters=command(BotCommands.StartCommand, case_sensitive=True)
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            log,
            filters=command(BotCommands.LogCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            restart_bot,
            filters=command(BotCommands.RestartCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(
            confirm_restart, filters=regex("^botrestart") & CustomFilters.sudo
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            ping,
            filters=command(BotCommands.PingCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            bot_help,
            filters=command(BotCommands.HelpCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            bot_stats,
            filters=command(BotCommands.StatsCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            task_status,
            filters=command(BotCommands.StatusCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(status_pages, filters=regex("^status"))
    )
    TgClient.bot.add_handler(
        MessageHandler(
            torrent_search,
            filters=command(BotCommands.SearchCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(torrent_search_update, filters=regex("^torser"))
    )
    TgClient.bot.add_handler(
        MessageHandler(
            get_users_settings,
            filters=command(BotCommands.UsersCommand, case_sensitive=True)
            & CustomFilters.sudo,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            send_user_settings,
            filters=command(BotCommands.UserSetCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        CallbackQueryHandler(edit_user_settings, filters=regex("^userset"))
    )
    TgClient.bot.add_handler(
        MessageHandler(
            ytdl,
            filters=command(BotCommands.YtdlCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            ytdl_leech,
            filters=command(BotCommands.YtdlLeechCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            gallery_dl,
            filters=command(BotCommands.GallerydlCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            gallery_dl_leech,
            filters=command(BotCommands.GallerydlLeechCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )
    TgClient.bot.add_handler(
        MessageHandler(
            hydra_search,
            filters=command(BotCommands.NzbSearchCommand, case_sensitive=True)
            & CustomFilters.authorized,
        )
    )

    # --- Hark patch: plain/forwarded links auto-run /ytdl; forwarded TG media auto-run /mirror ---
    import copy as _copy, re as _re
    _url_re = _re.compile(r"https?://[^\s<>\"']+")

    def _clone(message, client, text):
        m = _copy.copy(message)
        m._client = client
        m.text = text
        m.caption = None
        return m

    # --- Hark patch: Instagram posts (images/carousels) via gallery-dl ---
    import asyncio as _asyncio, os as _os, shutil
    _ig_post_re = _re.compile(r"instagram\.com/(?:[^/]+/)?p/")

    async def _gallery_dl(message, url):
        from bot.helper.telegram_helper.message_utils import send_message as _sm, edit_message as _em
        import html as _html
        note = await _sm(message, f"Instagram 帖子下载中（gallery-dl）：\n{_html.escape(url)}")
        args = ["/app/mltbenv/bin/gallery-dl", "--proxy", "http://10.10.10.250:7890",
                "-d", "/instagram", "-o", "directory=[]",
                "-f", "{username}_{shortcode}_{num}.{extension}", url]
        if _os.path.exists("/app/cookies.txt"):
            args[1:1] = ["--cookies", "/app/cookies.txt"]
        try:
            proc = await _asyncio.create_subprocess_exec(*args, stdout=_asyncio.subprocess.PIPE, stderr=_asyncio.subprocess.STDOUT)
            out, _ = await _asyncio.wait_for(proc.communicate(), timeout=1800)
            out = out.decode(errors="ignore")
            files = [l.strip().lstrip("# ") for l in out.splitlines() if l.strip().startswith(("/instagram", "# /instagram"))]
            if proc.returncode == 0 and files:
                names = "\n".join(_os.path.basename(f) for f in files[:20])
                await _em(note, _html.escape(f"Instagram 已保存 {len(files)} 个文件到 20240920国行SSD1T/Instagram_downloads：\n{names}"))
            else:
                await _em(note, _html.escape(f"Instagram 下载失败：\n{out[-800:]}"))
        except Exception as e:
            await _em(note, _html.escape(f"Instagram 下载出错：{e}"))


    # --- Hark patch: X/Twitter posts via gallery-dl (original images + original mp4), named by post text ---
    _x_re = _re.compile(r"(?:^|//|\.)(?:x|twitter)\.com/(?:i|[^/]+)/status/\d+", _re.I)

    async def _x_gallery(message, url):
        from bot.helper.telegram_helper.message_utils import send_message as _sm, edit_message as _em
        import html as _html, json as _json, glob as _glob, time as _time
        note = await _sm(message, f"X 帖子下载中（gallery-dl，原图/原视频）：\n{_html.escape(url)}")
        tmp = f"/downloads/.xtmp_{int(_time.time() * 1000)}"
        args = ["/app/mltbenv/bin/gallery-dl", "--proxy", "http://10.10.10.250:7890",
                "-D", tmp, "-f", "{tweet_id}_{num}.{extension}", "--write-metadata", url]
        if _os.path.exists("/app/cookies.txt"):
            args[1:1] = ["--cookies", "/app/cookies.txt"]
        try:
            proc = await _asyncio.create_subprocess_exec(*args, stdout=_asyncio.subprocess.PIPE, stderr=_asyncio.subprocess.STDOUT)
            out, _ = await _asyncio.wait_for(proc.communicate(), timeout=3600)
            out = out.decode(errors="ignore")
            media_files = sorted(p for p in _glob.glob(f"{tmp}/*") if not p.endswith(".json"))
            saved = []
            for p in media_files:
                meta = {}
                for j in (p + ".json", _os.path.splitext(p)[0] + ".json"):
                    if _os.path.exists(j):
                        meta = _json.load(open(j, encoding="utf-8"))
                        break
                text = _re.sub(r"https?://t\.co/\S+", "", meta.get("content") or "")
                text = _re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", text)
                text = _re.sub(r"\s+", " ", text).strip()[:120].strip() or str(meta.get("tweet_id") or "x")
                ext = _os.path.splitext(p)[1]
                base = text + (f"_{meta.get('num')}" if len(media_files) > 1 else "")
                dest = f"/downloads/{base}{ext}"
                if _os.path.exists(dest):
                    dest = f"/downloads/{base}_{meta.get('tweet_id')}{ext}"
                shutil.move(p, dest)
                saved.append(_os.path.basename(dest))
            shutil.rmtree(tmp, ignore_errors=True)
            if saved:
                await _em(note, _html.escape(f"X 已保存 {len(saved)} 个原文件到 mltb_downloads：\n" + "\n".join(saved[:20])))
            else:
                await _em(note, _html.escape(f"X 下载失败：\n{out[-800:]}"))
        except Exception as e:
            shutil.rmtree(tmp, ignore_errors=True)
            await _em(note, _html.escape(f"X 下载出错：{e}"))

    # --- Hark patch: forwarded TG media named by its caption (post text) ---
    def _tg_caption_name(message):
        import mimetypes as _mt
        cap = message.caption or ""
        cap = _re.sub(r"https?://\S+", "", cap)
        cap = _re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", cap)
        cap = _re.sub(r"\s+", " ", cap).strip()
        cap = _re.sub(r"(^| )-", r"\1－", cap)
        if not cap:
            return ""
        b = cap.encode("utf-8")[:200]
        cap = b.decode("utf-8", "ignore").strip()
        media = message.video or message.document or message.animation or message.audio or message.voice or message.video_note
        fn = getattr(media, "file_name", None) or ""
        ext = _os.path.splitext(fn)[1]
        if not ext:
            ext = _mt.guess_extension(getattr(media, "mime_type", None) or "") or (".mp4" if message.video or message.animation or message.video_note else "")
        name = cap + ext
        if _os.path.exists(f"/downloads/{name}"):
            name = f"{cap}_{message.id}{ext}"
        return name

    async def _auto_link_ytdl(client, message):
        if message.text and message.text.startswith("/"):
            return
        has_media = bool(message.video or message.document or message.animation or message.audio or message.voice or message.video_note)
        if has_media:
            cmd = f"/{BotCommands.MirrorCommand[0]}"
            nm = _tg_caption_name(message)
            if nm:
                cmd += f" -n {nm}"
            m = _clone(message, client, cmd)
            m.reply_to_message = message
            await mirror(client, m)
            return
        text = message.text or message.caption or ""
        urls = _url_re.findall(text)
        for ent in (message.entities or message.caption_entities or []):
            if getattr(ent, "url", None):
                urls.append(ent.url)
        seen = []
        for u in urls:
            u = u.rstrip(").,，。")
            if u not in seen:
                seen.append(u)
        for u in seen:
            if _x_re.search(u):
                _asyncio.create_task(_x_gallery(message, u))
                continue
            if _ig_post_re.search(u):
                _asyncio.create_task(_gallery_dl(message, u))
                continue
            await ytdl(client, _clone(message, client, f"/{BotCommands.YtdlCommand[0]} {u}"))

    TgClient.bot.add_handler(
        MessageHandler(
            _auto_link_ytdl,
            filters=(regex(r"https?://") | media) & private & CustomFilters.authorized,
        ),
        group=5,
    )

