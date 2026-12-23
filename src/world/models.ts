import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Kit, type Finish } from './kit.ts';

/** Landmarks modelled in Blender (scripts/blender/landmarks.py), merged to one geometry each. One that fails to load is left out. */
export async function loadModels(names: string[]) {
  const loader = new GLTFLoader();
  const load = async (name: string) => {
    const { scene } = await loader.loadAsync(`./models/${name}.glb`);
    scene.updateMatrixWorld(true);
    const kit = new Kit();
    scene.traverse((o) => {
      if (!(o instanceof THREE.Mesh)) return;
      const material = o.material as THREE.MeshStandardMaterial;
      const g: THREE.BufferGeometry = o.geometry.clone();
      // Files store small integers to save download; go back to plain numbers before moving anything.
      for (const [key, a] of Object.entries(g.attributes)) {
        const plain = new THREE.Float32BufferAttribute(a.count * a.itemSize, a.itemSize);
        for (let i = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) plain.setComponent(i, c, a.getComponent(i, c));
        g.setAttribute(key, plain);
      }
      kit.add(g.applyMatrix4(o.matrixWorld), material.color.getHex(), material.name.split('_')[0] as Finish);
    });
    return [name, kit.build()] as const;
  };
  const results = await Promise.allSettled(names.map(load));
  return Object.fromEntries(results.flatMap((r, i) => {
    if (r.status === 'fulfilled') return [r.value];
    console.warn(`Model ${names[i]} is unavailable, showing a plain block`, r.reason);
    return [];
  }));
}
