import React from 'react';
import { Composition } from 'remotion';
import { AkvireReel } from './AkvireReel';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="AkvireReel"
      component={AkvireReel}
      durationInFrames={900}
      fps={30}
      width={1080}
      height={1920}
    />
  );
};
