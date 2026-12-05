5 Dec 2026 TikTok revamp batch (4 x 20s). Render: cd here; python3 ttN_*.py (needs WITH_CHATTERBOX=1 setup; TT_OUT sets the output folder, default /tmp/tt_batch).
Mux with the safe loudness chain: loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.84 (video 3 needed I=-15, limit 0.76 for true peak).
Chatterbox needs a reference clip longer than 5 s (Kokoro ref text must be long enough).
