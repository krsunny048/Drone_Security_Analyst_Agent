# Aerial research clips | Source and use

The clips are local research materials. They are excluded from the app deployment, source and presentation ZIP archives. No Pexels material is used.

## Attribution and licensing

Stanford Drone Dataset (SDD), Stanford Computational Vision and Geometry Lab. A. Robicquet, A. Sadeghian, A. Alahi and S. Savarese, *Learning Social Etiquette: Human Trajectory Prediction in Crowded Scenes*, ECCV 2016.

- [Official dataset page and license notice](https://cvgl.stanford.edu/projects/uav_data/)
- [Public file mirror by Brendan Alvey](https://www.kaggle.com/datasets/brendanalvey/stanford-drone-dataset)
- [Creative Commons Attribution-NonCommercial-ShareAlike 3.0 Unported](https://creativecommons.org/licenses/by-nc-sa/3.0/)

Each video, derived thumbnail and local overlay capture retains the SDD terms. The modifications are trimming to source frames 343–1061 inclusive, removing audio, adding a single bottom padding row for even dimensions, H.264 transcoding and, for dashboard screenshots, overlays. Retain attribution, identify modifications, link the license and distribute adaptations under the same license where applicable. Do not assume a hiring presentation or a product deployment qualifies as noncommercial. Obtain separate permission from Stanford if the intended use is commercial or unclear. The local evidence does not establish participant releases. Use simulation for a public presentation unless use rights are settled.

| Local file under datasets/videos | Original path within the SDD mirror | Selection rationale | License |
|---|---|---|---|
| traffic.mp4 | videos/nexus/video4/video.mov | Road traffic, buses and cars, mixed activity | CC BY-NC-SA 3.0 |
| walkway.mp4 | videos/nexus/video3/video.mov | Pedestrians and crossing paths for continuity checks | CC BY-NC-SA 3.0 |
| parking.mp4 | videos/nexus/video5/video.mov | Vehicle clusters around the parking area | CC BY-NC-SA 3.0 |

Matching labels come from annotations/nexus/videoN/annotations.txt. They are used only for scoring. Directory names in the UI describe the intended task. The detections do not establish legal ownership, exact parking state, individual identity, intent or danger.

## Reproduction

On a permitted local research installation, use Python 3.12, install requirements-video.txt, run python download_model.py, and ensure FFmpeg is on PATH or use the Windows npm install. For the three source movies and original labels, run the following commands from the project root.

    python sdd_fetch.py annotations nexus3 nexus4 nexus5
    python sdd_fetch.py videos nexus3 nexus4 nexus5
    python aerial.py
    python benchmark_aerial.py
    python aerial_report.py

If the public mirror later requires login, manually download only the three listed videos and labels, then put each pair at datasets/raw/nexusN.mov and datasets/raw/nexusN.txt. No dataset credentials belong in the app. Each MP4 has a JSON sidecar recording exact source frame offset, dimensions, FPS and count. CSVs in datasets/telemetry carry one synthetic reading per output frame at frame index / FPS. Height, speed, heading, location and battery are generated scenario inputs. No GPS position or wall-clock capture time is inferred.

## Model provenance

The general path is [YOLOX Tiny](https://github.com/Megvii-BaseDetection/YOLOX/releases/tag/0.1.1rc0), trained for COCO. The dashboard specialist is [EdgeFirst YOLO11n tuned on VisDrone](https://huggingface.co/EdgeFirst/visdrone-yolo11-det), distributed under AGPL-3.0 by its publisher. It runs the 640 px FP32 ONNX export with normalized center-width-height output. Both model choices are for local evaluation. An additional exploratory trial used the [VisDrone YOLOv9 Tiny preview](https://huggingface.co/ander-alvarez/visdrone-yolo9-preview), whose model card identifies MIT weights and a five-epoch VisDrone fine-tune. Its ONNX metadata includes an inconsistent 80-class names list. The adapter follows the card's ten-class order and verifies the output shape. See detectors.py for class mapping. The general detector uses OpenCV DNN. The specialist uses ONNX Runtime CPU. Both feed supervision ByteTrack. No weights or training datasets are distributed in the app package.

Pexels was excluded because [its terms summary](https://help.pexels.com/hc/en-us/articles/900005880463-What-are-the-Terms-and-Conditions) restricts automated collection and ML uses. The fully annotated SDD source permits a controlled local noncommercial comparison with no manual-access dataset dependency.
