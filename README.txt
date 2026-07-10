Todo listo. La estructura quedó así:


    /media/disco1tb/taller-gil-flutter/
    ├── app/        ← Flutter (Android/iOS/Linux/Windows/Web/macOS)
    │   ├── lib/    ← código Dart
    │   ├── android/
    │   ├── windows/
    │   ├── linux/
    │   └── ...
    └── backend/    ← Flask API
        ├── app.py
        ├── models.py
        └── instance/ (SQLite BD)


    Para ejecutar:
    bash
    Backend
    cd /media/disco1tb/taller-gil-flutter/backend
    source venv/bin/activate && python app.py

    App Flutter Linux
    export PATH="$PATH:/home/fsociety/flutter/bin"
    cd /media/disco1tb/taller-gil-flutter/app
    flutter run -d linux
