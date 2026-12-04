import React, {useEffect, useState} from 'react';
import {Composition, continueRender, delayRender, staticFile} from 'remotion';
import {Film, FILM_FRAMES} from './film/Film';
import {WorldCheck} from './WorldCheck';
import {CamDemo} from './CamDemo';
import {Gallery} from './Gallery';
import {Smoke} from './film/Smoke';
import {CharGate} from './engine/Model';

// Шрифты грузим ДО первого кадра: неон и вставки рисуются в canvas и иначе выйдут запасным шрифтом.
const FONTS: [string, string][] = [['Nunito', 'fonts/Nunito.ttf'], ['Caveat', 'fonts/Caveat.ttf']];
const FontGate: React.FC<{children: React.ReactNode}> = ({children}) => {
  const [ok, setOk] = useState(false);
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all(FONTS.map(([n, u]) => new FontFace(n, `url(${staticFile(u)})`, {weight: '100 900'}).load().then((f) => (document as any).fonts.add(f))))
      .catch(() => null).then(() => { setOk(true); continueRender(h); });
  }, []);
  return ok ? <CharGate>{children}</CharGate> : null;
};
export const Root: React.FC = () => (
  <>
    <Composition id="Film" component={() => <FontGate><Film /></FontGate>} width={1920} height={1080} fps={30} durationInFrames={FILM_FRAMES} />
    <Composition id="Smoke" component={() => <FontGate><Smoke /></FontGate>} width={1920} height={1080} fps={30} durationInFrames={144} />
    <Composition id="WorldCheck" component={() => <FontGate><WorldCheck /></FontGate>} width={1920} height={1080} fps={30} durationInFrames={1000} />
    <Composition id="CamDemo" component={() => <FontGate><CamDemo /></FontGate>} width={1920} height={1080} fps={30} durationInFrames={225} />
    <Composition id="Gallery" component={() => <FontGate><Gallery /></FontGate>} width={1920} height={1080} fps={30} durationInFrames={14} />
  </>
);
