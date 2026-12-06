# Lium GPU pods: what worked and what didn't (2026-12-06)

Cost of the one run: RTX 3080 Ti spot pod, 35 min at $0.10/h, about $0.06. Spend caps at the TTL (`--ttl 1h` shows `$0.10` cap).

- CLI: `~/.lium-venv/bin/lium` (Python 3.12 venv; the default Python 3.15 cannot install `lium.io`). Key from `LIUM_API_KEY`; never print it. Register the SSH key once with `lium ssh-keys sync`.
- Rent: `lium up <node-id> --name godot-render --ttl 1h -y --json`. Remove at once after copying: `lium rm godot-render -y && lium ps`.
- Pod image is Ubuntu 24.04 with root SSH. Setup that worked: `apt-get update`, install `xvfb libgl1 libxcursor1 libxinerama1 libxrandr2 libxi6 libasound2t64 libfontconfig1`, download `Godot_v4.7.2-stable_linux.x86_64.zip` from the Godot releases page.
- Upload the repo with `tar --exclude=.git --exclude=build --exclude=dist --exclude=logs -czf - . | ssh ... 'tar xzf - -C /root/ar'`, then **delete `.godot` and run `godot --headless --path . --import`** on the pod: the Mac import cache does not load on Linux (a flood of `ERR_CANT_OPEN` and `Cannot call method 'get_image'`).
- Sweep: `godot --path . --rendering-driver opengl3 --resolution 1280x720 -- --self-test --world-shots=<prefix>:<City,City>` under `xvfb-run`. That is **llvmpipe software GL**, about 8-10 s a shot; the GPU is idle. 4 parallel runs on a 15 GB pod: one got killed (memory), keep it to 3.
- Vulkan on the card: needs `VK_ICD_FILENAMES` pointing at a file with `{"file_format_version":"1.0.0","ICD":{"library_path":"libGLX_nvidia.so.0","api_version":"1.3.0"}}`. Device shows as the RTX, but under Xvfb no frame is presented and the self-test watchdog fails ("frames stopped"). Untested: a real X server with the NVIDIA driver, or an EGL headless path, for the P4 frame-time check.
- Do not run `pkill -f <name>` over SSH: the pattern matches the SSH command line and kills your own shell (exit 255). Use `pkill -x`.
