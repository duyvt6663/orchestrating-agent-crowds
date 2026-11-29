// F04: the crowd loop as it stands after E01-E03, drawn with Research Crafter's diagram kit (docs/pr-assets/_kit).
// Every number comes from the record's tables: T01 and T02 (E02 round 2, tool-free), T03 (E03).
// Render from a research-crafter checkout:
//   PW=<dir with playwright-core> node docs/pr-assets/_kit/render.mjs <this file>
export default [
  {
    name: "f04-loops",
    title: "Two loops carry the evidence so far: building on the record, and a mixed review",
    note: "FAITHFUL: numbers from T01-T03 (E02 round 2, E03). E04 now tests keeping the record as notes opened on request.",
    nodes: [
      { id: "agent", text: "Agent writes an attempt\nwith the record: 80 of 150\nbeat best fit (blind: 5)", col: 0, row: 0 },
      { id: "verify", text: "Verifier scores it\nholdout kept hidden", col: 1, row: 0 },
      { id: "record", text: "Shared record\nbest attempts, dead ends\n(repeats 55 to 34)", kind: "added", col: 2, row: 1 },
      { id: "claim", text: "Agent proposes a claim\nwith citations", col: 0, row: 2 },
      { id: "panel", text: "Reviewers, 3 providers\nerrors overlap 0.32\n(0.73 within one)", kind: "outside", col: 1, row: 2 },
      { id: "vote", text: "Reliability-weighted vote\ncatches 10 of 17\n(majority vote: 7)", kind: "added", col: 2, row: 2 },
    ],
    edges: [
      { from: "agent", to: "verify" },
      { from: "verify", to: "record", label: "every attempt" },
      { from: "record", to: "agent", label: "next agents read it", kind: "added" },
      { from: "claim", to: "panel" },
      { from: "panel", to: "vote" },
      { from: "vote", to: "record", label: "accepted", kind: "added" },
    ],
    legend: { retained: "agents and checks", added: "measured to help", outside: "other providers" },
  },
];
