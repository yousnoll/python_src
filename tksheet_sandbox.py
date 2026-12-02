import tkinter as tk

from tksheet import Sheet

root = tk.Tk()
root.title("tksheet チェックボックス例")
root.geometry("600x400")

headers = ["選択", "選択2", "ID", "商品名", "価格"]
data = [
    [False, "☐", 1, "りんご", 150],
    [True,  "☑", 2, "バナナ", 120],
    [False, "☐", 3, "牛乳",   220],
    [False, "☐", 4, "食パン", 180],
    [False, "☐", 4, "🔴", 180], # やっぱり色は出ない
]

# NOTE: フィルター・ソート機能はウィジェットにはない。データ事態を入れ替える。
# self.sheet.set_sheet_data(sorted_data, reset_highlights=True)
sheet = Sheet(
    root,
    data=data,
    headers=headers,
    show_x_scrollbar=True,
    show_y_scrollbar=True,

    # NOTE: 行番号は普通これ使った方がいい気はするんだけど、どうなんだろう
    # 左端の行番号（1, 2, 3...）を消す（Treeviewらしさの最重要ポイント）
    show_row_index=False,
    #  左上の空白ボックスも消す
    show_top_left=False,
    # 選択セルの個別枠線を消して、行の帯選択だけにする
    # NOTE: これはかなり違和感ある
    # show_selected_cells_border=False,
)
sheet.pack(fill=tk.BOTH, expand=True)

# 5. 色やグリッド線を Treeview 風に調整
sheet.set_options(
    # グリッド線を背景と同じ白にして網目を消す（薄い線にしたい場合は "#f0f0f0"）
    table_grid_fg="#ffffff",
    # ヘッダーの背景を標準のボタン・ヘッダー風のグレーに
    header_bg="#f0f0f0",
    header_fg="#333333",
    header_grid_fg="#d9d9d9",
    # 行選択時のハイライト色（Windows標準の選択ブルー風）
    table_selected_rows_bg="#0078d7",
    table_selected_rows_fg="#ffffff",
    table_selected_rows_border_fg="#0078d7",
)

# 閲覧メインでもチェックボックスのクリック操作を有効にする
sheet.enable_bindings(
    "single_select",
    "row_select",
    "arrowkeys",
    "copy",
    "edit_cell",
)

# 誤: sheet.checkbox(column=0)
# 正: 列文字 "A" または スライスを指定する
sheet.checkbox("A")
# または sheet.checkbox(sheet[:, 0])

# 1列目以降は編集不可（閲覧専用）にしたい場合
for col in range(1, len(headers)):
    sheet.readonly_columns(columns=[col])

# チェック状態が変わったときのイベント取得
def on_checkbox_click(event):
    # 現在の全データからチェックが True の行を抽出
    checked_rows = [row for row in sheet.get_sheet_data() if row[0] is True]
    print("チェック済みの行:", checked_rows)

# 0列目がクリックされたら記号をトグル（反転）する
def on_cell_click(event):
    # NOTE: 文字列のチェックボックスを表示する場合
    # クリックされたセルが1列目なら切り替え
    selected = sheet.get_currently_selected()
    if selected and selected.column == 1:
        r = selected.row
        current = sheet.get_cell_data(r, 1)
        new_val = "☑" if current == "☐" else "☐"
        sheet.set_cell_data(r, 1, new_val)

    # NOTE: 行選択機能はないので、やるなら自分で選択しなければならない
    if selected:  # noqa: SIM102
        # すでにその行全体が選択されていなければ、行全体を選択し直す
        if selected.type_ != "row":
            sheet.select_row(selected.row, redraw=True)

# sheet.extra_bindings([("end_edit_cell", on_checkbox_click)])
sheet.extra_bindings("end_edit_cell", on_checkbox_click)

# sheet.extra_bindings([("cell_select", on_cell_click)])
sheet.extra_bindings("cell_select", on_cell_click)

root.mainloop()

# import tkinter as tk
# from tkinter import ttk

# from tksheet import Sheet


# class TksheetSandbox(tk.Tk):
#     def __init__(self):
#         super().__init__()
#         self.title("tksheet 動作確認サンドボックス（50列 × 500行）")
#         self.geometry("1000x600")

#         # 1. ダミーデータの生成（50列 × 500行）
#         self.headers = [f"列{c:02d}" for c in range(1, 51)]
#         self.all_data = [
#             [f"R{r:03d}-C{c:02d}" if c > 1 else f"商品_{r:03d}" for c in range(1, 51)]
#             for r in range(1, 501)
#         ]

#         # 2. 上部コントロールバー（検索・リセット・選択情報表示）
#         top_frame = ttk.Frame(self, padding=8)
#         top_frame.pack(fill=tk.X)

#         ttk.Label(top_frame, text="検索（全列対象）:").pack(side=tk.LEFT)
#         self.search_var = tk.StringVar()
#         self.search_var.trace_add("write", self.on_search)
#         search_entry = ttk.Entry(top_frame, textvariable=self.search_var, width=25)
#         search_entry.pack(side=tk.LEFT, padx=(5, 10))

#         ttk.Button(top_frame, text="条件クリア", command=self.reset_filter).pack(side=tk.LEFT)

#         self.info_label = ttk.Label(top_frame, text="行をクリックするとここにデータが表示されます", foreground="blue")
#         self.info_label.pack(side=tk.RIGHT, padx=10)

#         # 3. tksheet 本体の配置
#         self.sheet = Sheet(
#             self,
#             data=self.all_data,
#             headers=self.headers,
#             show_x_scrollbar=True,
#             show_y_scrollbar=True,
#         )
#         self.sheet.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

#         # 4. 閲覧専用の操作設定（編集不可・選択とコピーと列幅変更のみ許可）
#         self.sheet.enable_bindings(
#             "single_select",
#             "row_select",
#             "column_select",
#             "drag_select",
#             "arrowkeys",
#             "copy",
#             "column_width_resize",
#             "rc_select",
#         )

#         # 5. イベントの紐付け（行・セル選択時）
#         self.sheet.extra_bindings([
#             ("cell_select", self.on_row_select),
#             ("row_select", self.on_row_select),
#         ])

#         # 列幅を少しコンパクトに初期調整
#         self.sheet.set_all_column_widths(90)

#     def on_row_select(self, event):
#         """行やセルが選択されたときの処理"""
#         selected_rows = self.sheet.get_selected_rows()
#         if not selected_rows:
#             return
#         row_idx = list(selected_rows)[0]
#         row_data = self.sheet.get_row_data(row_idx)
#         # 先頭3列だけラベルに表示
#         self.info_label.config(text=f"選択行 [{row_idx + 1}行目]: {row_data[:3]} ...")

#     def on_search(self, *args):
#         """入力されたキーワードで全行をフィルタリング"""
#         keyword = self.search_var.get().strip().lower()
#         if not keyword:
#             self.sheet.set_sheet_data(self.all_data)
#             return

#         filtered = [
#             row for row in self.all_data
#             if any(keyword in str(cell).lower() for cell in row)
#         ]
#         self.sheet.set_sheet_data(filtered)

#     def reset_filter(self):
#         """検索条件のリセット"""
#         self.search_var.set("")
#         self.sheet.set_sheet_data(self.all_data)


# if __name__ == "__main__":
#     app = TksheetSandbox()
#     app.mainloop()