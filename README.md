# 사과게임과 AI 솔버

**[바로 플레이하기](https://yeongkyo1997.github.io/apple-game/)**

사각형으로 드래그해 합이 10이 되는 사과를 지우는 퍼즐 게임입니다. 제한 시간은 120초입니다. 판은 보통(10×17, 만점 170점)과 크게(15×25, 만점 375점) 중에서 고르며, 최고 점수는 크기별로 저장됩니다. 휴대폰 세로 화면과 터치를 지원합니다.
**AI 풀이** 버튼을 누르면 같은 판을 빔 서치가 푸는 과정을 보여줍니다. 솔버는 WASM으로 `game.html` 안에 들어 있어 서버 없이 브라우저에서 돌아갑니다.

## 솔버

`solver.cpp`는 지운 사과 수별로 층을 나눈 빔 서치입니다. 상태는 남은 합, 가능한 수의 개수, 고립된 사과 수로 평가합니다. 결과가 최적해라는 보장은 없습니다.

10×17 판을 맥미니 M4에서 잰 단일 스레드 점수입니다(새 판 400개, seed 777, 병렬화 전 버전).

| 방법 | 평균 점수 |
|---|---|
| 그리디 | 116.41 |
| 손평가, 빔 폭 50 | 133.78 |
| 손평가, 빔 폭 75 | 134.34 |
| 손평가 + 신경망, 빔 폭 50 | 133.98 |

신경망도 다시 학습시켜 봤지만, 같은 시간을 썼을 때 손평가를 이기지 못했습니다(새 판 1000개에서 -0.69 ± 0.27점, 빔 폭 100). 그래서 게임은 손평가 빔 서치를 씁니다.

## 개발

macOS 기준이며 C++17 컴파일러와 [uv](https://docs.astral.sh/uv/)가 필요합니다.

```sh
uv venv .venv
uv pip install --python .venv/bin/python numpy torch ziglang playwright
.venv/bin/playwright install chromium
./build.sh wasm                    # 판 크기별 s_*.so와 s_*.wasm 빌드
.venv/bin/python verify.py         # 경로를 재생해 규칙과 점수 검사(SIZE=15x25를 앞에 붙이면 큰 판)
.venv/bin/python integrate.py      # game_base.html + s_*.wasm -> game.html
.venv/bin/python test_game.py      # 브라우저에서 게임 검증
```

`game.html`은 생성 파일이므로 `game_base.html`이나 `integrate.py`를 고치세요. 실험 배경과 남은 작업은 [HANDOFF.md](HANDOFF.md)에 있습니다.
