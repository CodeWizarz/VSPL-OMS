// Single source of truth for the rejection-reason / defect-code vocabulary used across the app.
// Matches the authoritative 19 Rejection Types Master.
export const DEFECT_CODES = [
  { code: "DEF-SAND-INC", label: "Sand Inclusions (DEF-SAND-INC)" },
  { code: "DEF-SLAG-INC", label: "Slag Inclusions (DEF-SLAG-INC)" },
  { code: "DEF-SAND-CUT", label: "Sand cut (DEF-SAND-CUT)" },
  { code: "DEF-COLD-SHUT", label: "Cold Shut (DEF-COLD-SHUT)" },
  { code: "DEF-CHUNKY-GRAPH", label: "Chunky Graphite(BP) (DEF-CHUNKY-GRAPH)" },
  { code: "DEF-GRAPH-FLOAT", label: "Graphite Floatation(BP) (DEF-GRAPH-FLOAT)" },
  { code: "DEF-SHRINKAGE", label: "Shrinkage (DEF-SHRINKAGE)" },
  { code: "DEF-SHORT-POUR", label: "Short Pouring (DEF-SHORT-POUR)" },
  { code: "DEF-SURF-CRACKS", label: "Surface defects - Cracks (DEF-SURF-CRACKS)" },
  { code: "DEF-INTERNAL-UT", label: "Internal Defect(UT) (DEF-INTERNAL-UT)" },
  { code: "DEF-SURF-POROSITY", label: "Surface defects - Porosity (DEF-SURF-POROSITY)" },
  { code: "DEF-BLOWHOLES", label: "Blow holes (DEF-BLOWHOLES)" },
  { code: "DEF-PINHOLES", label: "Pin Holes (DEF-PINHOLES)" },
  { code: "DEF-DIM-ISSUES", label: "Dimensional Issues (DEF-DIM-ISSUES)" },
  { code: "DEF-TEST-HARDNESS", label: "Test fail - Hardness (DEF-TEST-HARDNESS)" },
  { code: "DEF-TEST-MICRO", label: "Test fail - Micro (DEF-TEST-MICRO)" },
  { code: "DEF-TEST-MECH", label: "Test Fail - Mechanical (DEF-TEST-MECH)" },
  { code: "DEF-TEST-CHEM", label: "Test Fail - Chemical (DEF-TEST-CHEM)" },
  { code: "DEF-OTHERS", label: "Others (DEF-OTHERS)" },
];
