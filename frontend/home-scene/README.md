# Kaizen homepage 3D scene

`main.js` contains the original Three.js scene source. The browser serves the prebuilt bundle at `static/js/home-scene.js` so the Django deployment does not require Node.js. For a change to the scene, run `npm install` and `npm run build` from this directory, then commit the updated static bundle. The original Three.js MIT license is distributed with the bundle at `static/js/three-license.txt`.

The scene is self-hosted, uses a procedurally generated environment, caps device pixel ratio, pauses when out of view or the tab is hidden, honors reduced motion, and provides an optimized static image when WebGL is unavailable. No external runtime asset or model service is required.
