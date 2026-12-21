// writes the GLSL of the flag cloth (src/crowd/flag-shader.mjs) for tests/cinema9-flags-glsl.py:  node tests/cinema9-flags-dump.mjs <dir>
import fs from 'node:fs'; import { FLAG_GLSL, FLAG_CONST } from '../src/crowd/flag-shader.mjs';
fs.writeFileSync(process.argv[2] + '/flag.glsl', FLAG_GLSL); fs.writeFileSync(process.argv[2] + '/const.json', JSON.stringify(FLAG_CONST)); console.log('flag glsl written');
