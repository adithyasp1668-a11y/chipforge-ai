import CodeMirror from "@uiw/react-codemirror";
import { StreamLanguage } from "@codemirror/language";
import { verilog } from "@codemirror/legacy-modes/mode/verilog";
import { oneDark } from "@codemirror/theme-one-dark";
const mode = StreamLanguage.define(verilog);
export default function Editor({ code, edit, locked }: any) {
  return (
    <CodeMirror
      height="350px"
      value={code}
      readOnly={locked}
      theme={oneDark}
      extensions={[mode]}
      basicSetup={{ foldGutter: false, autocompletion: false }}
      onChange={edit}
    />
  );
}
