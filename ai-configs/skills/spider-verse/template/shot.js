// Everything about ONE shot. Replace the example values; scene.js should not need changes.
// Positions are in picture pixels (W x H), times in seconds.
export const W = 1080, H = 1440;
export const DUR = 6.042;                      // length of the clip

// The user's recordings, played as they are. `end` is where each one stops.
export const VOICE = [{ src: 'assets/voiceover.mp3', start: 0, end: 5.5 }];

export const COLORS = { INK: '#140a22', PINK: '#ff2a8d', CYAN: '#18e0ff', YELLOW: '#ffd817', WHITE: '#fffaf0', VIOLET: '#4b1fa8' };

// kind: 'big' (slanted comic word) or 'caption' (narration box). Behind the subject unless front: true.
export const WORDS = [
  { kind: 'caption', front: true, text: 'SO,', at: [215, 175], size: 120, from: .22, to: 1.02 },
  { kind: 'big', text: 'WHAT', at: [220, 152], size: 165, from: 1.03, to: 1.76 },
  { kind: 'big', text: 'DO I', at: [855, 385], size: 170, from: 1.2, to: 1.76, fill: 'YELLOW', tilt: .08 },
  { kind: 'big', text: 'USE', at: [205, 545], size: 190, from: 1.46, to: 1.76 },
  { kind: 'big', text: 'A', at: [218, 370], size: 500, from: 1.78, to: 2.46 },
  { kind: 'big', text: 'I', at: [865, 370], size: 500, from: 1.84, to: 2.46, tilt: .06 },
  { kind: 'big', front: true, text: 'FOR?', at: [760, 890], size: 270, from: 2.08, to: 2.6, fill: 'PINK', tilt: -.14 },
  { kind: 'big', front: true, text: 'MAN,', at: [532, 1040], size: 440, from: 2.66, to: 3.05, fill: 'YELLOW', tilt: -.1 },
  { kind: 'caption', front: true, text: 'WHAT', at: [220, 150], size: 76, from: 3.02, to: 3.84, tilt: -.08 },
  { kind: 'caption', front: true, text: "DON'T", at: [575, 108], size: 76, from: 3.28, to: 3.84, fill: 'WHITE', tilt: .04 },
  { kind: 'caption', front: true, text: 'I', at: [875, 165], size: 90, from: 3.56, to: 3.84, tilt: .1 },
  { kind: 'big', text: 'USE', at: [320, 180], size: 235, from: 3.86, to: 4.74 },
  { kind: 'big', text: 'IT', at: [810, 190], size: 260, from: 4.42, to: 4.74, fill: 'YELLOW', tilt: .08 },
  { kind: 'big', text: 'FOR?', at: [540, 232], size: 340, from: 4.76, to: 9, fill: 'YELLOW', tilt: -.05 },
];

// Spiky explosion behind the biggest words.
export const BURSTS = [
  { at: [540, 400], r: 420, from: 1.76, to: 2.46, color: 'YELLOW', spikes: 16 },
  { at: [540, 235], r: 380, from: 4.74, to: 9, color: 'PINK', spikes: 18 },
];

// Slanted colour bars crossing the picture. dir: 1 left to right, -1 right to left.
export const SWIPES = [{ from: 3.0, dir: -1 }];

// One flat line that draws itself along the points while its tail reels in.
// draw and reel are [start, end] times. Each point is [x, y, passes behind the subject 0 or 1].
// Use points: [] for no line.
export const LINE = {
  draw: [.3, 2.3], reel: [.62, 2.62],
  points: [
    [-90, 960, 0], [60, 1070, 0], [150, 1230, 0], [320, 1345, 0], [560, 1375, 0], [790, 1320, 0], [900, 1205, 0],
    [820, 1095, 1], [580, 1040, 1], [330, 1065, 1], [150, 1000, 1], [80, 850, 1], [105, 690, 1], [215, 545, 1], [320, 420, 1],
    [330, 300, 1], [300, 215, 1], [345, 130, 1], [545, 82, 1], [745, 118, 1], [805, 175, 0], [720, 222, 0], [545, 240, 0], [365, 215, 0],
    [310, 165, 0], [375, 105, 1], [560, 70, 1], [820, 92, 1], [990, 215, 0], [1200, 330, 0],
  ],
};

// Hand-drawn circles round things in the room, drawn when the voice reaches them.
// keys follow the thing as the camera moves: [frame number, centre x, centre y, half width, half height]
export const CIRCLES = [
  { at: 3.86, color: 'CYAN', keys: [[90, 195, 560, 215, 320], [96, 213, 549, 200, 310], [108, 243, 546, 185, 285], [120, 263, 540, 165, 258], [132, 287, 530, 150, 235], [144, 301, 526, 140, 218]] },
  { at: 4.45, color: 'YELLOW', keys: [[108, 30, 765, 95, 105], [120, 83, 751, 92, 100], [132, 143, 724, 80, 92], [144, 192, 708, 76, 86]] },
  { at: 4.75, color: 'PINK', keys: [[108, 1052, 583, 62, 120], [120, 1013, 572, 82, 108], [132, 969, 575, 74, 100], [144, 937, 583, 76, 80]] },
];

// One flat-colour poster moment with a white sticker edge round the subject. null for none.
export const POSTER = { from: 2.64, to: 3.08 };

// [time, strength] jolt and colour split on stressed words.
export const HITS = [[.23, 5], [1.78, 11], [2.67, 20], [3.86, 5], [4.75, 10]];

// dots: strength of the printing dots. edge: colour edge round the subject. kick: extra edge on hits.
export const LOOK = { dots: .28, edge: 5, kick: 11 };
