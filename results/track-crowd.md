# Follow one person through a crowded room

YuNet 2023mar (OpenCV 5.1.0) + Kalman filter + rules · photo: the sample photo

Rules: count a face only above 0.90 · start after 3 good frames · predict at most 50 frames (2 s) · ignore detections more than 120 px from the prediction

## What happened

```
0.3 s  TRACKING    3 frames above 0.90: start tracking
0.4 s  PREDICTING  no face above 0.90: keep following by prediction
0.5 s  TRACKING    face found again where the tracker predicted (after 1 frames)
0.5 s  PREDICTING  no face above 0.90: keep following by prediction
0.6 s  TRACKING    face found again where the tracker predicted (after 1 frames)
0.6 s  PREDICTING  no face above 0.90: keep following by prediction
0.7 s  TRACKING    face found again where the tracker predicted (after 2 frames)
0.7 s  PREDICTING  no face above 0.90: keep following by prediction
0.8 s  TRACKING    face found again where the tracker predicted (after 1 frames)
0.8 s  PREDICTING  no face above 0.90: keep following by prediction
0.9 s  TRACKING    face found again where the tracker predicted (after 1 frames)
1.0 s  PREDICTING  no face above 0.90: keep following by prediction
1.2 s  TRACKING    face found again where the tracker predicted (after 4 frames)
1.2 s  PREDICTING  no face above 0.90: keep following by prediction
1.3 s  TRACKING    face found again where the tracker predicted (after 1 frames)
1.5 s  PREDICTING  no face above 0.90: keep following by prediction
1.7 s  TRACKING    face found again where the tracker predicted (after 4 frames)
1.7 s  PREDICTING  no face above 0.90: keep following by prediction
1.8 s  TRACKING    face found again where the tracker predicted (after 1 frames)
1.8 s  PREDICTING  no face above 0.90: keep following by prediction
1.9 s  TRACKING    face found again where the tracker predicted (after 1 frames)
2.0 s  PREDICTING  no face above 0.90: keep following by prediction
2.1 s  TRACKING    face found again where the tracker predicted (after 3 frames)
2.3 s  PREDICTING  no face above 0.90: keep following by prediction
2.3 s  TRACKING    face found again where the tracker predicted (after 1 frames)
2.4 s  PREDICTING  no face above 0.90: keep following by prediction
2.5 s  TRACKING    face found again where the tracker predicted (after 3 frames)
2.6 s  PREDICTING  no face above 0.90: keep following by prediction
2.6 s  TRACKING    face found again where the tracker predicted (after 1 frames)
2.8 s  PREDICTING  no face above 0.90: keep following by prediction
2.9 s  TRACKING    face found again where the tracker predicted (after 1 frames)
2.9 s  PREDICTING  no face above 0.90: keep following by prediction
3.0 s  TRACKING    face found again where the tracker predicted (after 1 frames)
3.1 s  PREDICTING  no face above 0.90: keep following by prediction
3.1 s  TRACKING    face found again where the tracker predicted (after 1 frames)
3.3 s  PREDICTING  no face above 0.90: keep following by prediction
3.3 s  TRACKING    face found again where the tracker predicted (after 1 frames)
3.4 s  PREDICTING  no face above 0.90: keep following by prediction
3.4 s  TRACKING    face found again where the tracker predicted (after 1 frames)
3.5 s  PREDICTING  no face above 0.90: keep following by prediction
5.3 s  TRACKING    face found again where the tracker predicted (after 45 frames)
5.5 s  PREDICTING  no face above 0.90: keep following by prediction
5.6 s  TRACKING    face found again where the tracker predicted (after 4 frames)
5.7 s  PREDICTING  no face above 0.90: keep following by prediction
5.7 s  TRACKING    face found again where the tracker predicted (after 1 frames)
5.9 s  PREDICTING  no face above 0.90: keep following by prediction
6.1 s  TRACKING    face found again where the tracker predicted (after 5 frames)
6.4 s  PREDICTING  no face above 0.90: keep following by prediction
6.6 s  TRACKING    face found again where the tracker predicted (after 6 frames)
6.8 s  PREDICTING  no face above 0.90: keep following by prediction
6.9 s  TRACKING    face found again where the tracker predicted (after 3 frames)
7.0 s  PREDICTING  no face above 0.90: keep following by prediction
7.0 s  TRACKING    face found again where the tracker predicted (after 2 frames)
7.3 s  PREDICTING  no face above 0.90: keep following by prediction
7.3 s  TRACKING    face found again where the tracker predicted (after 1 frames)
7.4 s  PREDICTING  no face above 0.90: keep following by prediction
7.5 s  TRACKING    face found again where the tracker predicted (after 4 frames)
7.6 s  PREDICTING  no face above 0.90: keep following by prediction
9.6 s  LOST        confidence too low for 2 s: stop, don't guess
11.0 s  TRACKING    3 frames above 0.90: start tracking
11.3 s  PREDICTING  no face above 0.90: keep following by prediction
11.4 s  TRACKING    face found again where the tracker predicted (after 2 frames)
11.4 s  PREDICTING  no face above 0.90: keep following by prediction
11.4 s  TRACKING    face found again where the tracker predicted (after 1 frames)
11.8 s  PREDICTING  no face above 0.90: keep following by prediction
11.8 s  TRACKING    face found again where the tracker predicted (after 1 frames)
12.0 s  PREDICTING  no face above 0.90: keep following by prediction
12.0 s  TRACKING    face found again where the tracker predicted (after 1 frames)
12.3 s  PREDICTING  no face above 0.90: keep following by prediction
12.3 s  TRACKING    face found again where the tracker predicted (after 1 frames)
12.6 s  PREDICTING  no face above 0.90: keep following by prediction
12.6 s  TRACKING    face found again where the tracker predicted (after 1 frames)
12.6 s  PREDICTING  no face above 0.90: keep following by prediction
12.8 s  TRACKING    face found again where the tracker predicted (after 4 frames)
12.9 s  PREDICTING  no face above 0.90: keep following by prediction
12.9 s  TRACKING    face found again where the tracker predicted (after 1 frames)
13.0 s  PREDICTING  no face above 0.90: keep following by prediction
13.2 s  TRACKING    face found again where the tracker predicted (after 6 frames)
13.4 s  PREDICTING  no face above 0.90: keep following by prediction
13.6 s  TRACKING    face found again where the tracker predicted (after 4 frames)
13.6 s  PREDICTING  no face above 0.90: keep following by prediction
13.7 s  TRACKING    face found again where the tracker predicted (after 1 frames)
```

## Numbers

- Frames: 345 (13.8 s at 25 fps) · LOST 37 · PREDICTING 174 · SEARCHING 8 · TRACKING 126
- While predicting, the tracker was off by at most 37 px (average 12 px)
- In the dark the AI's best score was 0.05 (cut-off 0.90)
