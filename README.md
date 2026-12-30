# KrishiRakshak
Local hackathon prototype for testing tomato, potato and bell pepper leaf screening in Nepal.

## Windows
Extract the whole ZIP to a writable folder. Install 64-bit Python 3.12 or 3.13 with the Python launcher. Double-click Start.bat. First launch installs packages in .venv and needs internet. Keep the terminal open and visit http://127.0.0.1:8501 if needed. Stop with Ctrl+C.

## Manual start
From the extracted KrishiRakshak folder, in a Python virtual environment, run

    python -m pip install -r requirements.txt
    python -m streamlit run app.py --server.address 127.0.0.1

For a reproducible test use Python 3.12, Streamlit 1.69.0 and ONNX Runtime 1.32.0 as tested here. Run python test_app.py for automated checks.

## Two-minute demo
1. Start in Practice mode. Open Community map and clear old practice reports if needed.
2. In Leaf check add tomato leaf 1 at Panauti. Submit again to demonstrate duplicate detection.
3. Select leaves 2 and 3 separately and submit each at Panauti.
4. Open Community map. Show the three-photo review notice and the table. Map tiles require internet and may contact an external map provider.
5. Switch language to नेपाली. Turn off practice mode for your own photos. Try a centered leaf with a plain background. Use Refresh map to see newly added records.
6. The pilot covers nine municipality centres. Edit places in app.py to expand it.

## Limits
The model runs locally and always chooses among 15 known labels. A crop mismatch or a score below 75% prevents reporting. This heuristic cannot reliably reject unrelated photos or unfamiliar diseases. Scores are not calibrated probabilities. Seek confirmation from an agricultural technician. No treatment recommendations or confirmed outbreak claims.
The five example photos share the training dataset family and are only a functional demo. Field performance in Nepal is unknown.
A notice is shown for three or more distinct image fingerprints in one municipality, crop and class in seven days. It does not count independent farmers. No push messages, authentication or expert moderation. Reports are shared only within this running installation. Keep this prototype local.
SQLite files practice.db and local.db store municipality, label, timestamp and an image fingerprint. The same processed photo is blocked for the lifetime of its database. Counts expire after seven days, records remain. Back up the files before changes. Do not publish them. Original photos are processed in memory.

## Attribution
Model and class order by imaflower, MIT as listed at https://huggingface.co/imaflower/plantvillage-mobilenetv3 . Original model card in models/README.md. Actual ONNX input is 224 square after resizing to 256 and centre cropping.
Sample photos from PlantVillage, https://github.com/spMohanty/PlantVillage-Dataset . Each JPG has a matching text file with its source. Mohanty, Hughes and Salathé (2016), Using Deep Learning for Image-Based Plant Disease Detection, https://doi.org/10.3389/fpls.2016.01419 .
