import tkinter as tk
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import zip_longest
from pathlib import Path
from tkinter import ttk
from typing import Final, Literal, assert_never

from PIL import Image, ImageOps, ImageTk

_DIR = Path("C:/Users/sleep/OneDrive/画像/狼と香辛料/icon")
_IMAGES = [Image.open(fp) for fp in _DIR.iterdir()]

# NOTE: 確定事項
# - Canvas は1つで、中に画像を並べる

# NOTE: 複数の描画を行い、1つの描画のように扱いたいとき、どうするべきか？
# アイテムのネストや部品のグループ化みたいな機能はない。
# 1. tagによるグループ化
#    移動や表示・非表示等を tag 単位で行える
# 2. 独自オブジェクトで管理
#    Canvas 上に存在する部品を作り、ID 一覧や、自分の位置、状態等を保持する
#    Canvas はあくまで描画先であり、このオブジェクトに従い描画（設定変更）する
# 3. 描画専用クラスとモデルを分離
#    2 からさらに分離した形。データと描画  
#    つまり、今の名称を使うなら
#    TileView
#     ├─ canvas
#     ├─ item_ids
#     └─ Tile
#         ├─ image
#         └─ display_image
#     こう考えると、Tile という名称は不適切だな。
#     Tile をタイル状に配置するのは View か、複数の TileView を管理する存在だろう

# 正方形前提ならタイルでいいのでは？
# いや？タイルも別に正方形じゃなくね？
# それはそれとしてタイルでもいいんじゃね？

@dataclass
class ImageTile:
    image: Image.Image | None = None
    x: float = 0
    y: float = 0
    width: float = 0
    height: float = 0
    display_image: ImageTk.PhotoImage | None = None

    # 座標 = coordinate だから coords で変更なのかな
    # rectangle みたいな複数座標のものも一括で定義できる＝座標だけも可能だが、位置の変更も可能
    # move は移動量指定
    # moveto は位置指定 coords に近い

    @property
    def point(self) -> tuple[int, int]:
        return (round(self.x), round(self.y))

    @property
    def isize(self) -> tuple[int, int]:
        return (round(self.width), round(self.height))

    

# これはデータクラスで作らないほうがよさそ
# View は違和感ある。item とか figure 
class ImageTileItem:
    def __init__(self, canvas: tk.Canvas):
        self.canvas: Final = canvas

        self._rect_iid: int | None = None
        self._image_iid: int | None = None

        self._iids: tuple[int, ...] = ()

        self._data = ImageTile()
        self._visible = True

        # TODO: 罫線を引く描画オブジェクトを持つべきだな

    def create(self) -> None:
        if self._image_iid is not None:
            raise RuntimeError

        self._rect_iid = self.canvas.create_rectangle(0, 0, 0, 0, fill="skyblue", width=1, outline="red")
        self._image_iid = self.canvas.create_image(0, 0, anchor="nw")

        self._iids = (
            self._rect_iid,
            self._image_iid,
        )

    def delete(self) -> None:
        if self._image_iid is not None:
            self.canvas.delete(self._image_iid)
            self._image_iid = None

    def refresh(self) -> None:
        self.set_bounds(
            self._data.x,
            self._data.y,
            self._data.width,
            self._data.height,
        )

        self.resize_image()

    # coords は座標だけど、そこで2点を扱うか？それとも
    def set_bounds(self, x: float, y: float ,width: float, height: float) -> None:
        self._data.x = x
        self._data.y = y
        self._data.width = width
        self._data.height = height

        # TODO: このタイミングで画像のリサイズをするべきだろうか？
        # print(self._rect_iid)
        # print(f"{x}, {y}, {width}, {height}")
        # print(f"{round(x)}, {round(y)}, {round(width)}, {round(height)}")
        # print(f"{int(x)}, {int(y)}, {int(width)}, {int(height)}")

        # TODO: round より int にした方が描画位置が求めてるものになるな
        # x = int(x)
        # y = int(y)
        # width = int(width)
        # height = int(height)

        # TODO: そもそも画像のサイズを合わせるべきか？

        if self._rect_iid is not None:
            # 境界線として考えると、両端分の 2 減らす必要がある
            # やっぱ int じゃないとズレてる？
            # self.canvas.coords(self._rect_iid, x, y, x + width - 2, y + height - 2)
            self.canvas.coords(self._rect_iid, x, y, x + width - 1, y + height - 1)

        if self._image_iid is not None:
            self.canvas.coords(self._image_iid, x, y)

    # TODO: ここで表示非表示も制御しないとダメじゃね？いやでもセットの時か？
    def resize_image(self) -> None:
        
        if self._data.image:
            # NOTE: pad の方が良い可能性
            # pad は指定サイズとなるようにリサイズした上で、空間を埋める。透過指定する必要はある。
            # TODO: 多分 rectangle 基準でリサイズと配置を変えないとダメかも？
            # そう考えるとバラバラに更新すんのおかしくね？
            resized_img = ImageOps.contain(self._data.image,self._data.isize)
            self._data.display_image = ImageTk.PhotoImage(resized_img)
        else:
            self._data.display_image = None

        if self._image_iid is not None:
            self.canvas.itemconfig(self._image_iid, image=self._data.display_image)

    @property
    def image(self) -> Image.Image | None:
        return self._data.image

    @image.setter
    def image(self, value: Image.Image | None) -> None:
        self._data.image = value
        # TODO: 更新するべき？

    @property
    def visible(self) -> bool:
        return self._visible

    @visible.setter
    def visible(self, value: bool) -> None:
        self._visible = value

        state = "normal" if value else "hidden"

        # TODO: こういうことするならタグのほうがいいのか？
        for iid in self._iids:
            self.canvas.itemconfig(iid, state=state)


# NOTE: タイル状に配置する奴も単独表示可能ではある。ただイメージの取得を遅延できないのが欠点。
# でも1枚設定でやればいいのか？
class GalleryView(ttk.Frame):
    def __init__(self, master, columns: int = 5):
        super().__init__(master, padding=20, style="Debug1.TFrame")

        self._columns = max(columns, 1)
        self._tiles: list[ImageTileItem] = []
        self._side_length: int = 0
        self._update_item_index: int = 0
        self._hoge_id: str | None = None


        self._resize_after_id: str | None = None

        self._seq_id: str | None = None

        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        # self._canvas: Final = tk.Canvas(self, bg="black", highlightthickness=0)
        self._canvas: Final = tk.Canvas(self,  bg="black",highlightthickness=0)
        self._canvas.grid(row=0, column=0, sticky="nsew")

        v_scrollbar = ttk.Scrollbar(self, orient="vertical")
        v_scrollbar.grid(row=0, column=1, sticky="ns")

        v_scrollbar.config(command=self._canvas.yview)
        self._canvas.config(yscrollcommand=v_scrollbar.set)

        self._canvas.bind("<Configure>", self._on_configure)

    @property
    def columns(self) -> int:
        return self._columns

    def set_columns(self, columns: int) -> None:
        self._columns = max(columns, 1)

    def set_images(self, images: Iterable[Image.Image]) -> None:
        for tile, image in zip_longest(self._tiles, images):
            # タイル側が None の場合は足りていないので追加する
            if tile is None:
                tile = ImageTileItem(self._canvas)
                tile.create()
                self._tiles.append(tile)

            tile.image = image
            tile.visible = image is not None

        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    # 更新方法療法できるようにする？それとも片方に統一する？
    # TODO: これここで指定する？それとも生成時に指定？あるいは両方？
    def refresh(self, mode: Literal["seq", "batch"] = "batch") -> None:
        # 逐次更新実行中ならキャンセルしてやり直す。
        if self._hoge_id is not None:
            self._canvas.after_cancel(self._hoge_id)

        # セル？タイル？の長さはすべて一致させる必要があるので、整数で計算する。
        cw = self._canvas.winfo_width()
        self._side_length = int(cw / self._columns)

        # NOTE: スペースを含めるなら計算
        # ただ、Item 側で調整しても良さそうではある
        # total_gap = gap * (columns - 1)
        # available_width = canvas_width - total_gap
        # cell_width = int(available_width / columns)

        if mode == "seq":
            self._update_item_index = 0
            self._hoge_id = self._canvas.after_idle(self._update_items_sequentially)
        elif mode == "batch":
            for index in range(len(self._tiles)):
                self._update_item_index = index
                self._update_current_index_item()

            self._update_items_completed()
        else:
            assert_never(mode)


    # NOTE: 引数で必要なもの渡す方がいい？
    def _update_current_index_item(self) -> None:
        item = self._tiles[self._update_item_index]
        row = self._update_item_index // self._columns
        column = self._update_item_index % self._columns

        x = column * (self._side_length + 0)
        y = row * (self._side_length + 0)

        item.set_bounds(x, y, self._side_length, self._side_length)
        item.resize_image()

    def _update_items_sequentially(self) -> None:
        self._update_current_index_item()

        self._update_item_index += 1

        # 更新する項目が残っているなら、逐次的な項目更新をし、残っていないなら項目更新を完了。
        if self._update_item_index < len(self._tiles):
            self._hoge_id = self._canvas.after_idle(self._update_items_sequentially)
        else:
            self._update_items_completed()
        
    def _update_items_completed(self) -> None:
        self._hoge_id = None
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))


    def _on_configure(self, event: tk.Event):
        if self._resize_after_id is not None:
            self._canvas.after_cancel(self._resize_after_id)

        self._resize_after_id = self._canvas.after(300, self._on_resized)

    def _on_resized(self) -> None:
        self.refresh()



class TrialView(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)

        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        gallery_view = GalleryView(self)
        gallery_view.grid(row=1, column=0, sticky="nsew")


        header_frame = ttk.Frame(self, style="Debug2.TFrame")
        header_frame.grid(row=0, column=0, sticky="ew")

        columns_var = tk.IntVar(value=5)

        combobox = ttk.Combobox(
            header_frame,
            textvariable=columns_var,
            values=[f"{i}" for i in range(1, 99)],
            width=5,
            state="readonly"
        )
        combobox.pack(side="left", padx=5)

        def _set_columns():
            gallery_view.set_columns(columns_var.get())

        ttk.Button(header_frame, text="Set Columns", command=_set_columns).pack(side="left", padx=5)

        def _set_images():
            gallery_view.set_images(_IMAGES[:10])

        ttk.Button(header_frame, text="Set Images", command=_set_images).pack(side="left", padx=5)

        def _clear_images():
            gallery_view.set_images([])

        ttk.Button(header_frame, text="Clear Images", command=_clear_images).pack(side="left", padx=5)

        ttk.Button(header_frame, text="Refresh", command=gallery_view.refresh).pack(side="left", padx=5)
