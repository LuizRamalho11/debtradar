"""DebtRadar: extrai quadros e mede mudanças visuais em vídeo local."""
import argparse
import json
import math
from pathlib import Path

import cv2


def analyze(source, output, interval, threshold):
    capture = cv2.VideoCapture(str(source))
    try:
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not capture.isOpened() or not math.isfinite(fps) or fps <= 0:
            raise ValueError("Não foi possível abrir o vídeo com um FPS válido.")
        output.mkdir(parents=True, exist_ok=False)
        stride = max(1, round(fps * interval))
        records = []
        previous = None
        index = 0
        width = height = 0
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            height, width = frame.shape[:2]
            if index % stride == 0:
                small = cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA)
                gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
                score = None if previous is None else float(cv2.absdiff(gray, previous).mean()) / 255
                change = score is not None and score >= threshold
                record = dict(segundos=index / fps, diferenca=score, mudanca_candidata=change)
                if previous is None or change:
                    name = f"quadro_{index:06d}.jpg"
                    ok, encoded = cv2.imencode(".jpg", frame)
                    if not ok:
                        raise ValueError("Falha ao codificar o quadro.")
                    (output / name).write_bytes(encoded.tobytes())
                    record["imagem"] = name
                records.append(record)
                previous = gray
            index += 1
        if index == 0:
            raise ValueError("O vídeo não contém quadros decodificáveis.")
        result = dict(arquivo=source.name, fps=fps, largura=width, altura=height,
                      quadros_decodificados=index, duracao_aproximada_s=index / fps,
                      intervalo_real_s=stride / fps, limiar=threshold, amostras=len(records),
                      mudancas=sum(row["mudanca_candidata"] for row in records), registros=records)
        (output / "resumo_video.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({k: v for k, v in result.items() if k != "registros"},
                         ensure_ascii=False, indent=2))
        return result
    finally:
        capture.release()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--file", required=True, type=Path, help="Arquivo de vídeo local")
    cli.add_argument("--interval", type=float, default=1.0, help="Amostragem em segundos")
    cli.add_argument("--threshold", type=float, default=0.15, help="Diferença normalizada mínima")
    cli.add_argument("--output", required=True, type=Path, help="Pasta nova para JPEGs e JSON")
    args = cli.parse_args()
    if not math.isfinite(args.interval) or args.interval <= 0:
        cli.error("--interval deve ser positivo e finito")
    if not 0 < args.threshold <= 1:
        cli.error("--threshold deve estar em (0, 1]")
    try:
        analyze(args.file, args.output, args.interval, args.threshold)
    except (OSError, ValueError, cv2.error) as error:
        cli.exit(1, f"Erro na análise: {error}\n")


if __name__ == "__main__":
    main()
