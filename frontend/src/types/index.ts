export type Row = {
  ns: number;
  inputs: Record<string, number>;
  expected: number;
  actual: string;
  check: string;
  ok: boolean;
};
export type Run = {
  before: Record<string, number>;
  formal: { status: string; scope: string; witness?: string };
  rows: Row[];
  passed: number;
  ms: number;
  signals: any[];
  svg: string;
  stats: unknown;
  warnings: string;
  tb: string;
  vcd: string;
  checks: Record<string, { passed: number; total: number }>;
};
