# The Cat Clearly Did Not Knock Over That Mug

Entry for the make.fun bounty
[u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d).

`main.py` is a pure Python standard-library renderer (no third-party
packages). It draws one square 1024×1024 picture — an orange tabby
sitting calmly beside a freshly toppled red coffee mug, coffee spilled
across the table, the cat wearing a look of total innocence (caption:
"I WAS NOWHERE NEAR IT.") — and writes it to `/output/entry.png`
(or `./entry.png` when `/output` does not exist).

The scene is built from analytic shapes (ellipses, polygons, capsules,
cubic Béziers) rasterised at 2× supersampling and box-downsampled for
antialiasing, then encoded as PNG with `zlib`/`struct`.

## Run

```sh
python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
