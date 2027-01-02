// The added layers and panels of the theatre, in the order they start (docs/EXT-CONTRACT.md). One path per line, relative to this folder.
export default [
  'monuments.mjs',        // later memorials: the site's 512 monuments as marks over the picture, off until switched on, labelled post-battle
  'tour.mjs',             // the site's 16 tour stops as camera positions
  'vegetation/index.mjs', // the vegetation of July 1863 (R20, Q21): fields, woodlots, orchards, trees, with state by date and tier; ?veg=off keeps it out
  'epilogue/index.mjs',   // the epilogue scene of 19 November 1863 (R22, Q28): platform, crowd, the President as a marked stand-in, programme, wording, swirl; ?epi=off keeps it out
];
