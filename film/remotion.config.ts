import {Config} from '@remotion/cli/config';
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setOverwriteOutput(true);
Config.setChromiumOpenGlRenderer('angle');
// Зерно раздувает файл при постоянном качестве, поэтому — постоянный битрейт (минута ≈ 75 МБ).
Config.setVideoBitrate('12M');
