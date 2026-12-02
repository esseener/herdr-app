// Agent 模型/程序选择器：由设置页用 openOverlay 打开，点击写回 settings.json。
// props: { role, kind, models }
import { View, div } from "gpui-kit";
import { v_flex } from "gpui-base";
import { props, closeOverlay, run, theme } from "herdr";

export default class AgentPicker extends View {
  render(cx) {
    const t = theme();
    const p = props() ?? {};
    const items = p.models ?? [];
    return v_flex()
      .id("agent-picker")
      .w_full()
      .max_h(420)
      .overflow_y_scroll()
      .p(6)
      .gap(2)
      .children(
        items.map((m, i) =>
          div()
            .id(`ap-${i}`)
            .px(10)
            .py(6)
            .rounded(6)
            .cursor_pointer()
            .hover((s) => s.bg(t.hover))
            .on_click(() => {
              run("app.set_agent", { role: p.role, kind: p.kind, value: m });
              closeOverlay();
            })
            .child(div().text_size(12.5).text_color(t.foreground).child(m)),
        ),
      );
  }
}
