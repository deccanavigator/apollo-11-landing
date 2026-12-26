# How the data was made

These scripts are kept as they were used. Each one reads and writes files in its own folder, and some run code from the previous one. You need `numpy scipy opencv-python rasterio cma faster-whisper` and `ffmpeg`.

## terrain

1. `get.py` reads the site window from the LROC relief and photos.
2. `sl.py` reads the surrounding area from SLDEM2015.
3. `build.py` joins them, removes the lunar module from the ground, recovers fine relief from the photo's shading, finds rocks, and writes `relieve-*.png`, `rocas.json` and `mapa.jpg`.

## trajectory

Needs `land.avi`: the 5 minute "Powered Descent" clip (102:40:49) from the Apollo Lunar Surface Journal video library.

1. `prep.py` lights the terrain as on landing day and extracts film frames.
2. `trk.py` (with `fit.py`) finds the camera position every two seconds.
3. `back.py` and `fine.py` measure the turns every half second, using the horizon and the ground's motion.
4. `att.py` and `ang.py` convert camera angles to the craft's attitude.
5. `lag.py` corrects the clock: the digital copy runs 3.5% slow. Its reference times come from phrases located in the audio with `asr.py`.
6. `traj.py`, `traj2.py` and `traj3.py` build the tables pasted into `index.html`. Only the output of `traj3.py` is used.
