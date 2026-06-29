import os
from pathlib import Path
from faster_whisper import WhisperModel
from deep_translator import GoogleTranslator

def process_audio(audio_path, model, translator):
    """1つの音声ファイルを処理して文字列を返す関数"""
    print(f"⏳ {audio_path.name} を文字起こし・翻訳中...")
    
    # 文字起こし（言語を英語に固定）
    segments, info = model.transcribe(str(audio_path), language="en")
    
    translated_lines = []
    
    # faster-whisperはジェネレータなので、ここで順次処理
    for segment in segments:
        en_text = segment.text.strip()
        # 空文字でなければ翻訳
        if en_text:
            ja_text = translator.translate(en_text)
            # タイムスタンプ
            time_info = f"[{int(segment.start)}秒 ~ {int(segment.end)}秒]"
            
            # 画面に出力
            print(f"{time_info}\n【EN】 {en_text}\n【JA】 {ja_text}\n")
            # ファイル保存用に追加
            translated_lines.append(f"{time_info}\n【EN】 {en_text}\n【JA】 {ja_text}\n")
    
    return "\n".join(translated_lines)

def process_directory(input_dir, output_dir):
    """ディレクトリ内の全音声ファイルを処理する関数"""
    
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    # 出力先ディレクトリが存在しない場合は自動で作成
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 処理対象とする音声ファイルの拡張子
    supported_exts = {".mp3", ".wav", ".m4a", ".flac"}
    
    # ディレクトリ内から音声ファイルをリストアップ
    audio_files = [f for f in input_path.iterdir() if f.is_file() and f.suffix.lower() in supported_exts]
    
    if not audio_files:
        print(f"⚠️ 指定されたディレクトリ ({input_dir}) に音声ファイルが見つかりません。")
        return
    
    print(f"📁 合計 {len(audio_files)} 個の音声ファイルが見つかりました。")
    print("🤖 Whisperモデルを初期化中... (1回だけ行います)\n")
    
    # ★重要: モデルの読み込みは最初の一回だけ行う（処理速度アップのため）
    model = WhisperModel("base", device="cpu", compute_type="int8")
    translator = GoogleTranslator(source='en', target='ja')
    
    # 見つかったファイルを順番に処理
    for audio_file in audio_files:
        try:
            translated_text = process_audio(audio_file, model, translator)
            
            # 出力ファイル名を作成（例: "元のファイル名_result.txt"）
            output_filename = output_path / f"{audio_file.stem}_result.txt"
            
            with open(output_filename, "w", encoding="utf-8") as f:
                f.write(translated_text)
            
            print(f"✅ 保存完了: '{output_filename.name}'")
            print("-" * 50) # 区切り線
            
        except Exception as e:
            print(f"❌ {audio_file.name} の処理中にエラーが発生しました: {e}")
            print("-" * 50)

if __name__ == "__main__":
    # 📝 変更箇所: 音声ファイルが入っているディレクトリのパス
    INPUT_DIR = "/home/toi/project/translate-toeic/audio"
    
    # 📝 変更箇所: 結果テキストを保存したいディレクトリのパス
    # （入力フォルダと同じでよければ INPUT_DIR を指定しても大丈夫です）
    OUTPUT_DIR = "/home/toi/project/translate-toeic/results"
    
    print("🚀 処理を開始します...")
    process_directory(INPUT_DIR, OUTPUT_DIR)
    print("🎉 全ての処理が完了しました！")
