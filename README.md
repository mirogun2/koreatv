# 한국 TV

홈 화면 왼쪽 **한국 TV**를 누르면 방송이 열립니다. 오른쪽 **넷플릭스**를 누르면 별도로 설치한 넷플릭스 앱이 열립니다. 홈 버튼으로 언제든 두 앱 선택 화면으로 돌아옵니다. 한국 TV의 [웹 시청 화면](https://mirogun2.github.io/koreatv/koreatv.html)도 이용할 수 있습니다.

- 오른쪽 44%는 두 줄로 나란히 배치한 채널 버튼입니다. Galaxy Tab A 가로 화면에서는 글자를 19px 굵게, 버튼을 66px 높이로 표시합니다. 선택한 채널은 파란색입니다. **나는 자연인이다**는 다른 채널을 볼 때 노란색으로 구분합니다.
- 시청 기록이 있으면 마지막 채널을, 없으면 **나는 자연인이다**를 엽니다. 영상 오른쪽 목록을 위로 밀면 다음 채널이 나옵니다.
- 처음부터 소리가 켜집니다. 화면 아래 오른쪽 **음소거**를 누르면 소리가 꺼집니다. 다시 들으려면 같은 자리에 있는 **소리 켜기**를 누르세요. 영상을 멈춘 상태에서도 소리를 켜고 끌 수 있습니다. 브라우저에서 자동 재생이 차단되면 **재생하기**를 누르세요. 유튜브 자동 자막은 끄지만 영상에 들어 있는 자막은 그대로 보입니다.
- 작은 화면에서 영상을 한 번 누르면 멈추고, 다시 누르면 이어서 재생합니다. 영상 아래 큰 버튼으로도 조작할 수 있습니다. 재생 중에는 파란색 **정지하기**, 멈췄을 때는 노란색 **재생하기**가 보입니다.
- 화면을 키우려면 영상을 빠르게 두 번 누르거나 아래쪽 **두 번 눌러 전체화면** 문구를 누르세요. 전체화면에서 한 번 누르면 목록으로 돌아옵니다. 외부 재생이 제한된 영상은 채널명 옆 **새 탭으로 열기**를 누르세요.
- TV 8개와 유튜브 20개를 관리합니다. 반복해서 재생이 막힌 TV Garden의 연합 뉴스는 목록에서 뺐습니다. 유튜브 **연합뉴스TV**를 이용하세요. 현재 표시되는 채널은 27개입니다.

## 홈 화면 관리

KoreaTV를 기본 홈 앱으로 설정하면 두 버튼이 화면을 절반씩 차지합니다. 삼성 홈과 다른 앱은 삭제하지 않습니다. 삼성 홈으로 돌아가려면 설정에서 기본 홈 앱을 변경하거나 이 태블릿에 USB로 연결한 PC에서 다음 명령을 실행합니다.

```powershell
adb shell cmd package set-home-activity --user 0 com.sec.android.app.launcher/.activities.LauncherActivity
```

다시 두 버튼을 사용하려면 다음 명령을 실행합니다.

```powershell
adb shell cmd package set-home-activity --user 0 app.koreatv.player/.Home
```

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
| [EBS 1 교육](https://tvgarden.world/tv/kr/IvsuFrM7fgKeFe) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [EBS 2 교육](https://tvgarden.world/tv/kr/mMfQkG8CWfVeNj) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [MBC 실시간](https://tvgarden.world/tv/kr/GCDtsdmWOrJKEn) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [SBS 실시간](https://tvgarden.world/tv/kr/hI9SMCGhwuM1Tn) | 예 · HLS | HEAD·GET 200, M3U8 본문 및 Chrome 영상 재생 확인 |
| [TV조선 예능](https://tvgarden.world/tv/kr/qfMepn6hwcvIUS) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |
| [tvN 예능방송](https://tvgarden.world/tv/kr/ALMRp6hUXQ2Vmy) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |
| [연합 뉴스](https://tvgarden.world/tv/kr/Waq68sXpLCovwO) | 아니요 · iframe | 외부 재생 오류 150으로 목록에서 제외, 자동 재검사 대상 |
| [어서와 한국은](https://tvgarden.world/tv/kr/DtgYVbjB754i8Q) | 아니요 · iframe | TV Garden에서 확인한 영상 전용 iframe으로 Chrome 재생 확인 |

- 3번 MBC는 대전 MBC, 4번 SBS는 울산방송입니다. TV Garden 원본 검색에는 그대로 보관한 방송사 원본명(`sourceName`)을 사용합니다.

- [iptv-org 채널 정보](https://iptv-org.github.io/api/channels.json)에서 국가가 KR인 채널명을 정확히 대조한 뒤 [스트림 정보](https://iptv-org.github.io/api/streams.json)의 채널 ID를 연결합니다. 스트림 제목이 지역 방송사명으로 다르게 적힌 경우에도 채널 이름을 바꾸지 않습니다.
- TV Garden의 연합 뉴스는 오류 150이 반복되어 시청 목록에서 제외했습니다. 원본은 재검사용으로 보관합니다.

- 화면 자체에 광고나 지구본을 넣지 않았습니다. 외부 영상의 자체 안내와 광고는 해당 제공자가 관리합니다. 직링크 재생 실패 시 또는 파일 주소로 iframe 채널을 열 때는 TV Garden 원본을 대신 표시하므로 그 사이트의 화면과 재생 버튼이 보일 수 있습니다. 이 경우 플레이어 안에서 재생을 눌러야 할 수 있습니다. 다른 도메인의 원본 페이지 내부 오류는 바깥 화면에서 모두 감지할 수 없습니다.

## 유튜브

공식 채널 페이지의 HTML에서 채널 ID를 확인했습니다. 실시간 채널은 영상 소유자 정보를 대조했습니다. ‘옛능’은 [MBC 옛능 영상](https://www.youtube.com/watch?v=KnaYcKbN50k)을 제공하는 MBC 공식 예능 아카이브 **올끌(All of MBClassic)**에 연결합니다.

| 채널명 | UC ID | mode |
| --- | --- | --- |
| [나는 자연인이다](https://www.youtube.com/@Jayeonin_MBN) | `UCLtOnhCSyMjJHVrHu8C0niQ` | playlist |
| [농사 이야기](https://www.youtube.com/@mosire_Local) | `UCmW283zhPSQRrzMYff_ldig` | playlist |
| [KBS 교양](https://www.youtube.com/@KBSLife) | `UCHlSeJxRIXZWMARC2oMwmcQ` | playlist |
| [SBS 교양](https://www.youtube.com/@sbs_dali) | `UCPx-7AKiN1Z_qEVKhLQ5pAw` | playlist |
| [MBC 오분순삭](https://www.youtube.com/@5minstealer) | `UC9idb-NIhZrI6wkPesc3MUg` | playlist |
| [MBC 예능모음](https://www.youtube.com/@MBC_officialchannel) | `UCiwQRG2sCcfjKkgxMEdJGPg` | playlist |
| [MBC 예능](https://www.youtube.com/@MBCentertainment) | `UCiBr0bK06imaMbLc8sAEz0A` | playlist |
| [MBC 옛날예능](https://www.youtube.com/@MBCentertainment_classic) | `UChY4PXxJI0aJYsGT1X6INWA` | playlist |
| [tvN 예능](https://www.youtube.com/@tvNJoy_official) | `UC78PMQprrZTbU0IlMDsYZPw` | playlist |
| [tvN 인기예능](https://www.youtube.com/@Diggle) | `UCWYzc_p0GgfCepIWDHGFmEg` | playlist |
| [tvN 예능클립](https://www.youtube.com/@tvNDENT) | `UCsRIHt5FkbGc6cQtCxt-ufA` | playlist |
| [tvN 몰아보기](https://www.youtube.com/@sharp_ing) | `UCwNVDlUgdBlmVWRPy4Nk0Dw` | playlist |
| [tvN 드라마](https://www.youtube.com/@tvNDRAMA_official) | `UC9w-h_ciMmX64TcLRcb1xPg` | playlist |
| [KBS 예능](https://www.youtube.com/@KBSEnt) | `UCK1sVuXaDvJeNwl9noN5nOA` | playlist |
| [KBS 드라마](https://www.youtube.com/KBSdrama) | `UChpjIaEgwtDZtmWEkzFulSA` | playlist |
| [SBS 드라마](https://www.youtube.com/@sbscatch) | `UC3re3ueOE_6VZK85zlEUWFA` | playlist |
| [SBS 옛날예능](https://www.youtube.com/@BBACKENT) | `UCvRIeQeTZDHRcqVZRu0XBug` | playlist |
| [MBN 예능](https://www.youtube.com/@MBNentertainment) | `UCNpirWAcUohKojMB_8eLWFA` | playlist |
| [YTN 뉴스](https://www.youtube.com/@ytnnews24/live) | `UChlgI3UHCOnwUGzWzbJ3H5w` | live |
| [연합뉴스TV](https://www.youtube.com/@yonhapnewstv23/live) | `UCTHCOPwqNfZ0uiKOvFyhGwg` | live |

- **playlist** 18개는 채널 ID의 UC를 UU로 바꿔 전체 업로드 재생목록을 엽니다. **live** 2개는 UC ID로 실시간 방송을 엽니다.
- [YouTube IFrame Player API](https://developers.google.com/youtube/iframe_api_reference)에서 오류 101·150 등을 받으면 `nextVideo()`로 같은 재생목록의 다음 영상을 시도합니다. 한 번 채널을 선택할 때마다 최대 10회까지 건너뜁니다.
- 다음 영상이 없는 실시간 채널에서 오류가 나면 Android 앱이 방송사의 공식 `/live` 페이지를 확인합니다. 채널 ID가 일치하고 현재 생방송 중이며 외부 재생이 허용된 영상만 같은 플레이어에서 다시 엽니다. 확인하지 못했을 때나 웹에서 실시간 재생이 막혔을 때는 **새 탭으로 열기**를 누르세요. 웹에서 재생이 막힌 영상은 앱과 재생 결과가 다를 수 있습니다.
- TV는 표시명, 유튜브는 채널 ID로 마지막 선택을 기억합니다. 이전 TV 채널명으로 저장해 둔 기록도 복원합니다.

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
py -3.13 -B -X utf8 scripts\daily.py --frames
py -3.13 -B -X utf8 -m unittest scripts.test_refresh scripts.test_daily
```

`scripts/refresh.py`는 TV만 검사합니다. 유튜브 항목은 기본 검사와 `--frames` 검사 모두에서 제외합니다. `type`이 `youtube`이면 HEAD 요청, iptv-org 검색, TV Garden 조회, 재생 검사, 주소 변경을 모두 건너뜁니다.

1. TV 직링크에 HEAD를 보내 최종 200과 M3U8 또는 MPEG-TS 유형을 확인합니다. 실패하면 이름으로 후보를 찾고, 새 M3U8은 GET 본문도 검사합니다. 이어서 TV Garden 원본의 동영상 소스를 검사합니다. 광고용 video 태그는 무시합니다.
2. 교체하지 못한 직링크는 보존하고 `disabled`로 표시합니다. 다음 실행 때 원래 주소와 대체 주소를 다시 검사합니다. 처음부터 iframe으로 제공된 채널은 직링크가 없다는 이유로 제외하지 않습니다.
3. `--frames`는 TV Garden 재생 화면에서 현재 프로그램 링크를 다시 읽고 외부 iframe에서 실제 영상 재생을 검증합니다. 구조가 달라지면 그 채널만 건너뜁니다. 이 옵션 없이 실행하면 기존 iframe의 HTTP 상태만 확인하며 재생 불가 표시를 임의로 풀지 않습니다.
4. GitHub 실행 서버와 실제 시청 환경에서 외부 영상의 재생 결과가 다를 수 있습니다. 서버에서만 발생한 YouTube 오류 101·150이나 시간 초과는 기존 iframe의 HTTP 응답과 프레임 차단 설정을 다시 확인합니다. 이 검사를 통과하면 기존 활성 상태를 유지하고 재생 미확인으로 기록합니다. 영상이 삭제되거나 iframe이 차단되면 비활성화합니다.
5. 채널명과 순서는 고정됩니다. 주소나 활성 상태에 변화가 있을 때만 HTML을 교체하고 `logs/refresh.log`에 UTC 기준으로 변경 내용을 추가합니다. PC 직접 실행은 커밋하거나 푸시하지 않습니다.

## 매일 오전 5시 자동 점검

[GitHub Actions](.github/workflows/refresh.yml)는 매일 한국 시간 오전 5시(UTC 전날 20시)에 [daily.py](scripts/daily.py)를 실행합니다. 서버가 혼잡할 때는 시작이 늦어질 수 있습니다. PC와 태블릿을 꺼 둬도 작동합니다. **Actions → Refresh Korea TV → Run workflow**로 직접 실행할 수 있습니다.

1. **나는 자연인이다**를 먼저 확인합니다. 최신 영상의 재생이 막히는 경우에 대비해 같은 채널의 다른 공개 영상에서 채널 ID와 외부 재생 허용 여부를 확인한 후 예비 영상으로 저장합니다. 이 채널은 자동 삭제하지 않습니다.
2. TV는 기존 링크 검증과 대체 주소 검색을 수행합니다. 유튜브는 별도로 채널 소유자, 업로드 목록과 공개 영상 정보 또는 생방송 여부를 확인합니다. 공식 주소가 사라지면 동일한 UC ID의 채널로만 복구합니다. 이 검사는 실제 태블릿의 국가별 재생을 보장하지 않습니다.
3. 서로 다른 날짜에 세 차례 복구하지 못한 채널은 시청 목록에서 제외합니다. 같은 날 여러 번 검사해도 한 번만 집계합니다. 확인이 불가능한 응답은 실패 횟수에 넣지 않습니다. 복구된 채널은 다시 표시합니다.
4. [실패 횟수](logs/health.json) 또는 시청 목록에 변경이 있을 때만 커밋하고, HTML이 변경될 때만 Pages를 다시 빌드합니다. 시청 중인 영상은 중단하지 않습니다. 갱신된 목록은 앱을 다시 열면 반영됩니다. 워크플로 실행 실패 시 진단 로그를 14일간 보관합니다.

## 포함한 재생 코드

기본 HLS 재생을 지원하지 않는 브라우저를 위해 [hls.js](https://github.com/video-dev/hls.js) 1.7.5 경량판을 HTML 안에 넣었습니다. 소스 맵 참조를 제거했으며 원 저작권 고지와 Apache License 2.0 전문을 함께 포함했습니다.
