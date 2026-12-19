# mini-jam-153

This is my entry for [mini-jam-153-fishing](https://itch.io/jam/mini-jam-153-fishing)

Ported to the web with [pygame-ce](https://github.com/pygame-community/pygame-ce), [moderngl](https://github.com/moderngl/moderngl) and [pgweb](https://github.com/szabolcsdombi/pgweb), the same code runs on desktop and in the browser.
The original source of the entry is at [443bd68](https://github.com/szabolcsdombi/mini-jam-153/tree/443bd68d1d72d01f8d2571afb834278394566448).

[Download](https://szabolcsdombi.itch.io/mini-jam-153)

```
pip install -r requirements.txt
python desktop.py
```

Play in the browser:

```
podman build . -t mini-jam-153 && podman run --rm -p 8000:80 mini-jam-153
```

## Controls

Shoot: click
Continue: <kbd>ENTER</kbd>
Menu: <kbd>ESCAPE</kbd>

![](https://t.dombi.dev/t.svg?for=mini-jam-153-readme)
