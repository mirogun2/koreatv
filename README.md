# 한국 TV

태블릿에서 **KoreaTV** 앱이나 [시청 페이지](https://mirogun2.github.io/koreatv/koreatv.html)를 여세요. 왼쪽 70%는 영상, 오른쪽 30%는 두 열로 된 채널 목록입니다. 목록에는 TV 8개와 유튜브 20개가 있습니다. 제목이 긴 버튼을 누르면 화면 위에 전체 이름이 나옵니다.

- 처음에는 음소거 상태입니다. **소리 켜기**를 누르면 소리가 납니다. 같은 기기와 브라우저에서 다시 열면 마지막 채널로 돌아갑니다.
- 재생 중에 영상을 두 번 누르거나 아래 **전체화면**을 누르세요. 한 번 더 누르면 목록으로 돌아옵니다.
- 유튜브가 외부 재생을 허용하지 않으면 아래 **새 탭으로 열기**를 누르세요. 앱에서는 기기의 외부 브라우저나 유튜브 앱으로 연결됩니다.
- 회색 TV 버튼은 지금 재생할 수 없는 채널입니다. 선택하면 **방송 없음**이 표시됩니다.

## PC에서 열기

폴더에 있는 `koreatv.html` 한 파일에 채널 배열, 스타일, 재생 코드가 들어 있습니다. 재생하려면 인터넷에 연결돼 있어야 합니다. 일부 외부 플레이어는 파일 주소에서 작동하지 않으므로 PC에서는 다음 명령을 권합니다.

```powershell
Set-Location -LiteralPath "$HOME\koreatv\pages"
py -3.13 -B -X utf8 scripts\refresh.py --serve
```

이 PC에서는 상위 폴더의 **한국TV열기.cmd**를 두 번 눌러도 됩니다. PC 전용 [시청 화면](http://127.0.0.1:8765/koreatv.html)이 열립니다. 종료할 때는 실행 창에서 Ctrl+C를 누릅니다. 시청 화면 이외의 파일은 제공하지 않습니다.

## TV Garden 채널 8개와 재생 방식

2026년 12월 20일 한국 회선에서 PC용 Chrome으로 확인했습니다. 3번 MBC와 4번 SBS는 기존 지역 방송을 그대로 재생합니다. 해외 접속 결과는 국가에 따라 다를 수 있습니다. 갱신 뒤에는 [변경 기록](logs/refresh.log)과 HTML 상단의 채널 배열을 확인하세요.

| 채널명과 원본 | 직링크 사용 | 검증 결과 |
| --- | --- | --- |
| [EBS 1TV](https://tvgarden.world/tv/kr/IvsuFrM7fgKeFe) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [EBS 2TV](https://tvgarden.world/tv/kr/mMfQkG8CWfVeNj) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [MBC](https://tvgarden.world/tv/kr/GCDtsdmWOrJKEn) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [SBS](https://tvgarden.world/tv/kr/hI9SMCGhwuM1Tn) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [TVCHOSUN JOY](https://tvgarden.world/tv/kr/qfMepn6hwcvIUS) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |
| [tvN D ENT](https://tvgarden.world/tv/kr/ALMRp6hUXQ2Vmy) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |
| [Yonhap News TV](https://tvgarden.world/tv/kr/Waq68sXpLCovwO) | 아니요 · iframe | 외부 재생 오류 150으로 비활성, 자동 재검사 대상 |
| [어서와 한국은 처음이지](https://tvgarden.world/tv/kr/DtgYVbjB754i8Q) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |

- 3번 MBC의 원본은 대전 MBC(`HLCQ-DTV`), 4번 SBS의 원본은 울산방송(`HLDP-DTV`)입니다. 자동 갱신은 화면 표시명(`name`)과 별도로 보관한 원본명(`sourceName`)으로 해당 방송을 찾습니다. 다른 채널은 표시명과 원본명이 같습니다.
- [iptv-org 채널 정보](https://iptv-org.github.io/api/channels.json)에서 국가가 KR인 채널명을 정확히 대조한 뒤 [스트림 정보](https://iptv-org.github.io/api/streams.json)의 채널 ID를 연결합니다. 스트림 제목이 지역 방송사명으로 다르게 적힌 경우에도 채널 이름을 바꾸지 않습니다.
- TV Garden 원본 8개 중 Yonhap News TV는 비활성 상태로 복원했습니다. 재생할 수 없는 TV 채널은 목록에 회색으로 남기고 복구되면 다시 활성화합니다. 유튜브의 연합뉴스TV와는 별도로 관리합니다.
- 화면 자체에 광고나 지구본을 넣지 않았습니다. 외부 영상의 자체 안내와 광고는 해당 제공자가 관리합니다. 직링크 재생 실패 시 또는 파일 주소로 iframe 채널을 열 때는 TV Garden 원본을 대신 표시하므로 그 사이트의 화면과 재생 버튼이 보일 수 있습니다. 이 경우 플레이어 안에서 재생을 눌러야 할 수 있습니다. 다른 도메인의 원본 페이지 내부 오류는 바깥 화면에서 모두 감지할 수 없습니다.

## 유튜브 24시간

공식 채널 페이지의 HTML에서 채널 ID를 확인했습니다. 실시간 채널은 영상 소유자 정보를 대조했습니다. ‘옛능’은 [MBC 옛능 영상](https://www.youtube.com/watch?v=KnaYcKbN50k)을 제공하는 MBC 공식 예능 아카이브 **올끌(All of MBClassic)**에 연결합니다.

| 채널명 | UC ID | mode |
| --- | --- | --- |
| [나는 자연인이다](https://www.youtube.com/@Jayeonin_MBN) | `UCLtOnhCSyMjJHVrHu8C0niQ` | playlist |
| [농부 농사이야기 모시레](https://www.youtube.com/@mosire_Local) | `UCmW283zhPSQRrzMYff_ldig` | playlist |
| [KBS 교양](https://www.youtube.com/@KBSLife) | `UCHlSeJxRIXZWMARC2oMwmcQ` | playlist |
| [달리 (SBS DALI)](https://www.youtube.com/@sbs_dali) | `UCPx-7AKiN1Z_qEVKhLQ5pAw` | playlist |
| [오분순삭](https://www.youtube.com/@5minstealer) | `UC9idb-NIhZrI6wkPesc3MUg` | playlist |
| [엠뚜루마뚜루](https://www.youtube.com/@MBC_officialchannel) | `UCiwQRG2sCcfjKkgxMEdJGPg` | playlist |
| [MBCentertainment](https://www.youtube.com/@MBCentertainment) | `UCiBr0bK06imaMbLc8sAEz0A` | playlist |
| [옛능 (MBC 옛날 예능)](https://www.youtube.com/@MBCentertainment_classic) | `UChY4PXxJI0aJYsGT1X6INWA` | playlist |
| [tvN Joy](https://www.youtube.com/@tvNJoy_official) | `UC78PMQprrZTbU0IlMDsYZPw` | playlist |
| [디글 (Diggle)](https://www.youtube.com/@Diggle) | `UCWYzc_p0GgfCepIWDHGFmEg` | playlist |
| [tvN D ENT](https://www.youtube.com/@tvNDENT) | `UCsRIHt5FkbGc6cQtCxt-ufA` | playlist |
| [샾잉 (#ing)](https://www.youtube.com/@sharp_ing) | `UCwNVDlUgdBlmVWRPy4Nk0Dw` | playlist |
| [tvN DRAMA](https://www.youtube.com/@tvNDRAMA_official) | `UC9w-h_ciMmX64TcLRcb1xPg` | playlist |
| [KBS Entertain](https://www.youtube.com/@KBSEnt) | `UCK1sVuXaDvJeNwl9noN5nOA` | playlist |
| [KBS Drama](https://www.youtube.com/KBSdrama) | `UChpjIaEgwtDZtmWEkzFulSA` | playlist |
| [SBS Catch](https://www.youtube.com/@sbscatch) | `UC3re3ueOE_6VZK85zlEUWFA` | playlist |
| [빽능 (SBS 옛날 예능)](https://www.youtube.com/@BBACKENT) | `UCvRIeQeTZDHRcqVZRu0XBug` | playlist |
| [MBN Entertainment](https://www.youtube.com/@MBNentertainment) | `UCNpirWAcUohKojMB_8eLWFA` | playlist |
| [YTN](https://www.youtube.com/@ytnnews24/live) | `UChlgI3UHCOnwUGzWzbJ3H5w` | live |
| [연합뉴스TV](https://www.youtube.com/@yonhapnewstv23/live) | `UCTHCOPwqNfZ0uiKOvFyhGwg` | live |

- **playlist** 18개는 채널 ID의 UC를 UU로 바꿔 전체 업로드 재생목록을 엽니다. **live** 2개는 UC ID로 실시간 방송을 엽니다.
- [YouTube IFrame Player API](https://developers.google.com/youtube/iframe_api_reference)에서 오류 101·150 등을 받으면 `nextVideo()`로 같은 재생목록의 다음 영상을 시도합니다. 한 번 채널을 선택할 때마다 최대 10회까지 건너뜁니다.
- 다음 영상이 없는 실시간 채널에서 오류가 나면 Android 앱이 방송사의 공식 `/live` 페이지를 확인합니다. 채널 ID가 일치하고 현재 생방송 중이며 외부 재생이 허용된 영상만 같은 플레이어에서 다시 엽니다. 확인하지 못했을 때나 웹에서 실시간 재생이 막혔을 때는 **새 탭으로 열기**를 누르세요. 이 조회는 앱에서 시청할 때만 이뤄지며 정기 갱신 대상에는 포함되지 않습니다.
- TV는 표시명, 유튜브는 채널 ID로 마지막 선택을 기억합니다. 이름이 같은 tvN D ENT 두 항목도 구분합니다.

## Android 앱

[android-app](android-app)은 최소 Android 8.0(API 26), 대상 API 34로 빌드한 가로 전용 WebView 앱입니다. 화면을 켜 둔 상태로 상태 표시줄과 내비게이션 바를 숨깁니다. GitHub Pages를 불러오지 못하면 APK에 포함한 같은 버전의 HTML을 엽니다. 영상 재생에는 인터넷이 필요합니다.

JDK 17, Gradle 8.9, Android SDK Platform 34, Build Tools 35.0.0과 platform-tools를 준비하고 JAVA_HOME과 ANDROID_HOME을 설정합니다. 저장소 루트에서 다음 명령으로 디버그 APK를 빌드하고 설치합니다.

```powershell
gradle -p android-app :app:assembleDebug
adb devices
adb install -r android-app/app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n app.koreatv.player/.Player
```

기존 앱을 업데이트할 때는 기존 설치본과 같은 서명이 필요합니다. 일반 Gradle 디버그 서명으로 빌드한 파일과 기존 기기용 서명이 다를 수 있습니다. APK와 서명 자료, 기기 로그는 저장소에 포함하지 않습니다.

앱은 광고 도메인과 유튜브의 광고 요청 경로를 검사합니다. 광고 표시가 감지되면 해당 영상만 음소거하고 16배속 재생과 건너뛰기를 시도합니다. 광고가 끝나면 원래 음소거 상태와 재생 속도를 복원합니다. 최신 WebView에서는 문서 시작 시 감지 코드를 실행합니다. 이 기능이 없는 구형 WebView에서는 공개 임베드 플레이어 스크립트를 로드할 때 앱 내부에서 감지 코드를 함께 실행합니다. 유튜브의 화면 구조나 광고 방식이 바뀌면 일부 광고가 남을 수 있습니다.

## 갱신과 검증

위의 폴더에서 실행합니다. 기본 검사는 Python 3.13과 curl로 동작합니다. 이 PC에는 iframe 영상 검사에 쓰는 Playwright와 Chromium이 있습니다.

```powershell
py -3.13 -B -X utf8 scripts\refresh.py
py -3.13 -B -X utf8 scripts\refresh.py --frames
py -3.13 -B -X utf8 -m unittest scripts.test_refresh
```

유튜브 항목은 기본 검사와 `--frames` 검사 모두에서 제외합니다. `type`이 `youtube`이면 HEAD 요청, iptv-org 검색, TV Garden 조회, 재생 검사, 주소 변경을 모두 건너뜁니다.

1. TV 직링크에 HEAD를 보내 최종 200과 M3U8 또는 MPEG-TS 유형을 확인합니다. 실패하면 이름으로 후보를 찾고, 새 M3U8은 GET 본문도 검사합니다. 이어서 TV Garden 원본의 동영상 소스를 검사합니다. 광고용 video 태그는 무시합니다.
2. 교체하지 못한 직링크는 보존하고 `disabled`로 표시합니다. 다음 실행 때 원래 주소와 대체 주소를 다시 검사합니다. 처음부터 iframe으로 제공된 채널은 직링크가 없다는 이유로 제외하지 않습니다.
3. `--frames`는 TV Garden 재생 화면에서 현재 프로그램 링크를 다시 읽고 외부 iframe에서 실제 영상 재생을 검증합니다. 구조가 달라지면 그 채널만 건너뜁니다. 이 옵션 없이 실행하면 기존 iframe의 HTTP 상태만 확인하며 재생 불가 표시를 임의로 풀지 않습니다.
4. GitHub 실행 서버와 실제 시청 환경에서 외부 영상의 재생 결과가 다를 수 있습니다. 서버에서만 발생한 YouTube 오류 101·150이나 시간 초과는 기존 iframe의 HTTP 응답과 프레임 차단 설정을 다시 확인합니다. 이 검사를 통과하면 기존 활성 상태를 유지하고 재생 미확인으로 기록합니다. 영상이 삭제되거나 iframe이 차단되면 비활성화합니다.
5. 채널명과 순서는 고정됩니다. 주소나 활성 상태에 변화가 있을 때만 HTML을 교체하고 `logs/refresh.log`에 UTC 기준으로 변경 내용을 추가합니다. PC 직접 실행은 커밋하거나 푸시하지 않습니다.

## GitHub Actions

[refresh.yml](.github/workflows/refresh.yml)은 GitHub 저장소에 올라간 뒤 UTC 00:17, 06:17, 12:17, 18:17에 실행하도록 설정했습니다. 수동 실행은 Actions의 **Refresh Korea TV → Run workflow**를 사용합니다. `main`의 루트를 Pages 원본으로 사용하는 구성입니다. [index.md](index.md)는 Pages 루트에서 시청 파일로 이동시키는 안내 파일입니다.

HTML이 바뀔 때만 변경된 채널 이름을 영문 커밋 메시지에 넣고 HTML과 누적 로그를 푸시합니다. 기본 토큰으로 푸시하면 [Pages 빌드가 자동 시작되지 않으므로](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) 워크플로가 별도로 빌드를 요청합니다. 실행이 실패하면 로그를 14일간 아티팩트로 보관합니다. PC의 파일은 GitHub에서 자동 동기화되지 않습니다.

## 포함한 재생 코드

기본 HLS 재생을 지원하지 않는 브라우저를 위해 [hls.js](https://github.com/video-dev/hls.js) 1.7.5 경량판을 HTML 안에 넣었습니다. 소스 맵 참조를 제거했으며 원 저작권 고지와 Apache License 2.0 전문을 함께 포함했습니다.
