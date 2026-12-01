# ERA5·GLORYS12 재분석자료 후처리 및 관측 비교

한반도 주변의 기상·해양 재분석자료를 Python으로 처리하고, 서울 종관기상관측(ASOS) 및 동해·외연도 해양기상부이 자료와 비교한 실습이다. ERA5에서는 2 m 기온과 10 m 풍속을, GLORYS12에서는 표층 수온과 해류 및 수온의 수직 구조를 다룬다.

실습 범위는 이미 생산된 재분석자료의 추출·가공·시각화와 관측 비교다. 대기·해양 수치모델의 직접 구동은 향후 과제다. 재분석 생산에 관측자료 동화(data assimilation)가 사용되며 이번 비교에 사용한 관측도 동화에 포함됐을 가능성이 있다. 아래 지표의 해석 범위는 해당 기간의 관측 일치도에 한정된다.

## Project Highlights

- **서울 기온·풍속** — 기상청 서울 ASOS 108번의 공식 좌표에서 ERA5를 추출해 시간자료 168쌍을 비교했다. 기온의 상관계수는 0.911~0.918로 풍속의 0.785~0.789보다 높았다.
- **표층과 수직 구조** — GLORYS12의 표층 수온·염분·해류를 지도에 나타내고, 37°N 단면과 실제 층간 수심 간격을 사용해 수온의 수직 변화를 살펴봤다.
- **동해·외연도 비교** — 두 부이의 31일 수온을 비교했다. 외연도는 동해보다 일별 변화의 상관이 높았고 평균 저온 편향은 더 컸다. 서울과 동해에서는 선형 보간 후 상관이 높아졌지만 MAE와 RMSE도 증가했다.

## 기술 스택

| 용도 | 도구 |
| --- | --- |
| 실행 환경 | Windows, Python 3.13.5, `.venv` |
| 격자 자료 처리 | xarray, h5netcdf·h5py(NetCDF), NumPy, SciPy(선형 보간) |
| 관측 전처리·일치도 계산 | pandas, NumPy |
| 시각화 | Matplotlib, Cartopy |

## 데이터 출처와 분석 범위

| 자료 | 저장 파일 및 기간 | 공간·시간·수직 해상도 |
| --- | --- | --- |
| [Copernicus CDS ERA5 단일층 재분석](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) | `data/raw/era5_20240701_20240707.nc` · 2024-07-01 00:00~07-07 23:00 UTC | 북위 33~39°, 동경 124~132°. 0.25° × 0.25°, 1시간 간격, 168 × 25 × 33(시간 × 위도 × 경도). 지상 2 m 기온 및 10 m 바람 성분만 사용 |
| [Copernicus Marine GLORYS12V1](https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description) | `data/raw/glorys12_202407.nc` · 2024-07-01~07-31 UTC | 북위 33~39°, 동경 약 124~131.9167°. 1/12°, 일평균, 31 × 27 × 73 × 96(시간 × 수심 × 위도 × 경도, 3차원 해양 변수 기준). 제품의 50개 수심층 중 0.494~222.475 m의 비균일한 27개 층이 저장됨 |
| [기상청 종관기상관측(ASOS)](https://data.kma.go.kr/data/grnd/selectAsosRltmList.do?pgmNo=36) | `data/raw/asos_seoul_20240701_20240708.csv` · 2024-07-01 00:00~07-08 23:00 KST | 서울(108) 지점 시간자료 192행. ERA5와 겹치는 07-01 09:00~07-08 08:00 KST의 168시간을 평가 |
| [기상청 해양기상부이](https://data.kma.go.kr/data/grnd/selectAsosRltmList.do?pgmNo=52) | `data/raw/buoy_202407.csv` · 다운로드 범위는 2024-07-01~08-01 KST | 동해(22105)·외연도(22108) 지점 시간자료 총 1,474행. 7월 UTC 일평균으로 변환해 지점별 31일 평가 |

ERA5 NetCDF의 주요 좌표는 `valid_time`, `latitude`, `longitude`이며 자료 변수는 `t2m`(K), `u10`, `v10`(m/s)이다. GLORYS12 NetCDF는 `time`, `depth`, `latitude`, `longitude`를 사용하며 분석에는 `thetao`(해수 잠재수온, °C), `so`(염분, 파일 단위 `1e-3`), `uo`, `vo`(m/s)를 사용한다.

## 프로젝트 구조

```text
weather-numerical-modeling/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/                  # 다운로드한 NetCDF·관측 CSV, 로컬 전용
│   └── processed/            # 재생성 가능한 중간 CSV 및 GLORYS12 평가 CSV
├── notebooks/                # 현재 비어 있음
├── outputs/
│   ├── era5/                 # 그래프 6개와 평가 CSV
│   └── glorys12/             # 표층 염분 지도를 포함한 그래프 7개
└── scripts/
    ├── era5_example_practice/      # 01~10 및 서울 ASOS 좌표 모듈
    └── glorys12_example_practice/  # 01~09
```

| 주요 전처리·평가 파일 | 구조 |
| --- | --- |
| `data/processed/seoul_weather.csv` | 168행. UTC 시각, 바람 성분, 풍속·풍향, 섭씨 기온 |
| `data/processed/interpolation_comparison.csv` | 168행. UTC 시각, 두 추출 방식의 기온·풍속 및 방식 간 차이(선형 − 최근접) |
| `data/processed/era5_asos_merged.csv` | 168행. 위 항목에 KST 시각, 관측 기온·풍속·풍향 및 QC 플래그 추가 |
| `data/processed/buoy_daily_202407.csv` | 62행. 지점 코드·이름, UTC 날짜, 평균 수온, 유효 관측 횟수와 확보율 |
| `data/processed/glorys12_buoy_merged.csv` | 62행. 지점별·날짜별 부이 일평균과 두 방식의 표층 수온 |
| [ERA5 평가 CSV](outputs/era5/evaluation_metrics.csv) · [GLORYS12 평가 CSV](data/processed/glorys12_evaluation.csv) | 자료별 4행의 평가 지표. GLORYS12 표에는 관측 지점과 표본 수 포함 |

## ERA5 처리 및 서울 ASOS 비교

서울 ASOS 108번의 공식 WGS84 좌표는 **37.57142°N, 126.9658°E**이며 주소는 서울특별시 종로구 송월길 52 서울기상관측소다. 기상청 관측지점 안내의 이력표에는 이 위치의 지점 기록이 2010-08-16부터 종료일 없이 표시된다. 2024년을 포함한 수도권 기후변화 보고서에서도 같은 좌표를 사용한다. [기상청 지점 상세정보](https://data.kma.go.kr/tmeta/stn/selectStnDetail.do?isSelectStn=Y&pgmNo=82&stdStnNo=108) · [관측지점 안내와 이력표](https://data.kma.go.kr/resources/contents/main/202102_Guide_dataKMA.pdf#page=41) · [수도권 기후변화 보고서 표 1-1](https://www.kma.go.kr/kma/servlet/NeoboardProcess?bid=gongzi&callback=&fno=1&k=ATC202603031025421_5403af51-98a8-4e25-9a0c-3a3f42f6e509.pdf&mode=download&num=1193847&ses=USER_SESSION#page=11)

1. 서울 ASOS 공식 좌표에 가장 가까운 ERA5 격자(37.50°N, 127.00°E)에서 시계열을 꺼낸다. 기온은 K에서 °C로 변환하고, 풍속은 `sqrt(u10² + v10²)`, 기상학적 풍향은 `(180 + degrees(atan2(u10, v10))) % 360`으로 계산한다. 무풍일 때는 풍향을 결측 처리한다. 시계열과 2024-07-01 15:00 KST의 기온·풍속 공간 분포를 그린다.
2. 최근접 추출은 좌표별로 가장 가까운 격자값을 선택한다. 선형 보간은 위도와 경도 방향으로 인접 격자값을 가중 결합한다. 풍속은 `u10`, `v10`을 각각 추출하거나 보간한 뒤 벡터 크기로 계산한다. 서울 시계열 추출·파생변수 계산·보간 비교는 모두 같은 좌표를 사용한다. [서울 ASOS 좌표 모듈](scripts/era5_example_practice/seoul_asos.py)
3. ASOS CSV는 CP949로 읽고 디코딩 오류 시 UTF-8 BOM 형식을 시도한다. 서울(108)만 선택한 뒤 ERA5에 9시간을 더해 KST로 맞추고, 시각 기준 일대일 내부 결합을 한다. 온도·풍속·풍향의 QC 플래그는 보존한다. 원본과 결합본의 플래그가 모두 공란이며 스크립트에 플래그 기반 제외나 별도 이상치 제거 규칙은 없다. 결합본에서 평가에 쓰는 기온·풍속 값에는 결측이 없으며, 풍향은 평가 지표에 포함되지 않는다.

## GLORYS12 처리 및 해양기상부이 비교

1. 2024-07-01의 최상층(약 0.494 m)에서 수온과 염분을 지도에 표시한다. 해류의 동향·북향 성분 `uo`, `vo`로 유속 `sqrt(uo² + vo²)`를 계산하고 벡터를 함께 그린다. 대한해협에서 동해 남서부로 이어지는 상대적으로 강한 동북향 흐름이 보인다. 이 해류도는 하루의 일평균 분포를 보여 준다.
2. 37°N에서 경도–수심 단면을 만들면 따뜻한 상층과 그 아래의 낮은 수온이 나타난다. 황해 쪽 유효 수층은 상대적으로 얕고, 동해 쪽에는 더 깊은 저온층이 나타난다. 단면의 빈 영역은 육지·해저 아래 등 자료가 마스킹된 구간이다.
3. 황해(37.0°N, 125.0°E)와 동해(37.0°N, 130.5°E)에서 수온 프로파일을 추출한다. 인접 층의 수온 차를 실제 수심 간격으로 나눈 `ΔT/Δz`(°C/m)를 구간 중간 수심에 표시한다. 최솟값은 황해에서 12.44 m, −0.9700 °C/m, 동해에서 1.02 m, −0.3734 °C/m이었다. 동해의 최솟값은 맨 위 두 층 사이에 해당한다. 이 값은 선택한 날짜·격자에서 깊어질수록 수온이 가장 급하게 낮아지는 구간을 가리킨다.
4. 부이 CSV는 ASOS와 같은 인코딩 순서로 읽는다. KST에서 9시간을 빼 UTC로 변환하고, 7월 동안 지점별로 수온을 일평균한다. 하루 24개 중 결측이 아닌 관측이 18개 이상(75% 이상)인 날을 사용한다. 저장본에는 동해 22~24개/일, 외연도 18~24개/일이 포함된다. 이 확보율은 자료 수 기준이며 코드에는 별도 센서 QC 플래그나 이상치 필터가 없다.
5. 스크립트에 지정된 동해(37.4806°N, 129.9500°E)와 외연도(36.2500°N, 125.7500°E) 좌표에서 최상층 잠재수온을 최근접 또는 수평 선형 보간으로 추출한다. GLORYS12의 날짜를 정규화하고 부이 일평균과 지점별 UTC 날짜를 일대일로 결합한다. 수직 보간은 수행하지 않았다.

## 평가 결과

오차는 재분석값에서 관측값을 뺀 값이다. MAE는 절대오차의 평균, RMSE는 제곱오차 평균의 제곱근, BIAS는 부호가 있는 평균 오차, R은 피어슨 상관계수다. MAE·RMSE·BIAS는 각 변수와 같은 단위를 쓰며 R은 무차원이다. 표는 최종 재실행에서 생성한 두 평가 CSV의 값을 소수 넷째 자리까지 표시한다.

### ERA5와 서울 ASOS (방법별 168시간)

| 변수 | 추출 방식 | MAE | RMSE | BIAS | R |
| --- | --- | ---: | ---: | ---: | ---: |
| 기온 (°C) | 최근접 | 0.7253 | 0.9865 | −0.1521 | 0.9107 |
| 기온 (°C) | 선형 | 0.7445 | 1.0029 | −0.2788 | 0.9180 |
| 풍속 (m/s) | 최근접 | 1.1692 | 1.4914 | +0.8761 | 0.7852 |
| 풍속 (m/s) | 선형 | 1.1886 | 1.5249 | +0.9190 | 0.7888 |

- 기온은 두 방식 모두 풍속보다 R이 높아 관측의 시간 변화를 더 잘 따라갔다. 평균적으로 기온은 낮게, 풍속은 높게 나타났다. 기온과 풍속의 MAE·RMSE는 단위가 달라 크기를 직접 비교하기 어렵다.
- 최근접 기준 시간대별 평균 기온 오차는 07~12시 KST에 양수, 나머지 시간대에는 음수였다. 10시에 약 +0.60 °C, 20시에 약 −0.64 °C였으며, 반대 부호의 오차가 상쇄되어 전체 BIAS의 절댓값은 더 작다.
- 최근접 풍속의 시간대별 평균 오차는 24개 시간대 모두 양수였다. 15시에 약 +1.69 m/s로 가장 컸으며 19~21시에는 약 +0.03~+0.11 m/s로 작았다. 각 시간대는 7개 표본의 평균이므로 이 패턴은 비교 기간의 특성을 보여 준다.

![서울 ERA5 최근접 기온의 KST 시간대별 평균 편향](outputs/era5/hourly_temperature_bias.png)

![서울 ERA5 최근접 풍속의 KST 시간대별 평균 편향](outputs/era5/hourly_wind_bias.png)

### GLORYS12와 부이 표층 수온 (°C)

| 지점 | 추출 방식 | N(일) | MAE | RMSE | BIAS | R |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 동해 | 최근접 | 31 | 1.7207 | 2.0662 | −1.4879 | 0.6916 |
| 동해 | 선형 | 31 | 1.7390 | 2.0775 | −1.5206 | 0.7032 |
| 외연도 | 최근접 | 31 | 1.9591 | 1.9807 | −1.9591 | 0.9569 |
| 외연도 | 선형 | 31 | 1.9591 | 1.9807 | −1.9591 | 0.9569 |

- 두 지점 모두 평균적으로 차가운 편향(cold bias)이 나타났다. 외연도는 평균 약 1.96 °C 낮았지만 R이 약 0.957로 관측의 일별 변동을 잘 따라갔다. 동해는 절대 평균 편향이 더 작고 R은 약 0.69~0.70으로 낮았다. 동해 시계열에는 월 중후반 관측 수온의 상승을 충분히 따라가지 못한 구간이 보인다.
- 같은 표본에서 `RMSE² = BIAS² + mean((오차 − BIAS)²)`이다. 외연도는 RMSE와 절대 BIAS가 가까워 평균 차이가 오차의 대부분을 설명한다. 동해는 두 값의 차이가 더 커 평균 차이를 제거한 뒤에도 날짜별 오차가 상대적으로 크다. 높은 R은 동행성을 나타내며 평균 수준이나 변동 폭의 일치까지 보장하지 않는다.
- 선형 보간으로 ERA5 두 변수와 동해 수온의 R은 소폭 높아졌지만 MAE·RMSE도 커졌다. 외연도에서는 보간 방식 간 차이가 표의 자릿수에서 드러나지 않을 만큼 작았다. 공간 보간은 인접 격자값을 결합하므로 지점의 평균 편향이나 격자와 센서 간 대표성 차이를 자동으로 줄여 주지는 않는다.

![2024년 7월 1일 GLORYS12 표층 유속과 해류 벡터](outputs/glorys12/ocean_current_map.png)

![2024년 7월 1일 GLORYS12 표층 염분](outputs/glorys12/ocean_salinity_map.png)

![북위 37도 GLORYS12 경도–수심 수온 단면](outputs/glorys12/ocean_vertical_temperature.png)

![황해와 동해의 수직 수온 프로파일 및 층간 변화율](outputs/glorys12/thermocline_analysis.png)

![동해 부이와 GLORYS12 수온 비교](outputs/glorys12/glorys12_East%20Sea_comparison.png)

![외연도 부이와 GLORYS12 수온 비교](outputs/glorys12/glorys12_Oeyeondo_comparison.png)

## 자료 다운로드와 실행

### 원본 자료 받기

프로젝트 루트에 `data/raw/`를 만들고 원본 파일을 다음 조건과 이름으로 저장한다.

1. ERA5는 CDS 다운로드 양식에서 **Reanalysis**, **NetCDF**, **2 m temperature**, **10 m u-component of wind**, **10 m v-component of wind**를 선택한다. 2024년 7월 1~7일의 00:00~23:00 UTC 전체 시간, 영역 북 39°·서 124°·남 33°·동 132°를 지정한다. 압축 형태로 내려받았다면 풀어서 `data/raw/era5_20240701_20240707.nc`로 둔다. 스크립트가 읽는 시간 좌표명은 `valid_time`이다. [CDS 다운로드 양식](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download)
2. GLORYS12는 Global Ocean Physics Reanalysis(`GLOBAL_MULTIYEAR_PHY_001_030`)의 **일평균 3D** 자료(`cmems_mod_glo_phy_my_0.083deg_P1D-m`, 저장본 버전 표기 `202311`)를 선택한다. 2024년 7월 1~31일, 북위 33~39°·동경 124~132° 영역과 표층부터 222.4752 m 층까지 지정한다. 최소 변수는 `thetao`, `so`, `uo`, `vo`다. 다운로드한 `data/raw/glorys12_202407.nc`의 격자와 수심 선택 결과를 위 자료 표와 대조한다. [Copernicus Marine 데이터 접근](https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/services)
3. ASOS는 **시간자료**에서 서울(108), 2024년 7월 1~8일(KST)을 선택한다. `지점`, `일시`, `기온(°C)`, `풍속(m/s)`, `풍향(16방위)`, `기온 QC플래그`, `풍속 QC플래그`, `풍향 QC플래그`가 있는 CSV를 `data/raw/asos_seoul_20240701_20240708.csv`로 저장한다. [기상청 ASOS 다운로드](https://data.kma.go.kr/data/grnd/selectAsosRltmList.do?pgmNo=36)
4. 해양기상부이는 **시간자료**에서 동해(22105)와 외연도(22108), 2024년 7월 1일~8월 1일(KST)을 선택한다. `지점`, `일시`, `수온(°C)`가 있는 CSV를 `data/raw/buoy_202407.csv`로 저장한다. 7월 31일 UTC의 일평균에는 8월 1일 오전 KST 관측이 들어가므로 8월 1일까지 요청한다. [기상청 해양기상부이 다운로드](https://data.kma.go.kr/data/grnd/selectAsosRltmList.do?pgmNo=52)

다운로드는 각 제공처에서 로그인과 이용 조건 확인을 마친 뒤 진행한다. 자료와 산출물 가운데 그림과 평가 요약 CSV를 Git에 포함하며, 원본 자료, 중간 CSV, 계정 설정 파일은 로컬에 둔다.

### 자료 이용 및 재배포 조건

- **ERA5** — C3S/ECMWF, ERA5 hourly data on single levels, DOI `10.24381/cds.adbb2d47`. CDS의 CC BY 4.0 조건에 따라 출처와 라이선스를 표시하고 변경 여부를 밝혀 사용·재배포할 수 있다. 이 저장소의 그림과 요약은 2024년 ERA5 자료를 지역 추출, 단위 변환, 관측 결합한 결과다. [ERA5 자료 DOI](https://doi.org/10.24381/cds.adbb2d47) · [CDS 라이선스](https://cds.climate.copernicus.eu/licences/cc-by)
- **GLORYS12V1** — Global Ocean Physics Reanalysis(`GLOBAL_MULTIYEAR_PHY_001_030`)에서 표층·수직 구조 그림과 평가값을 만들었다. Copernicus Marine은 파생 산출물의 제공처와 제품 DOI 표시를 안내한다. 원자료나 제공처 산출물 자체를 재배포할 때는 서비스 라이선스의 별도 출처 표기 규정을 적용한다. Generated using E.U. Copernicus Marine Service Information. [제품 DOI 10.48670/moi-00021](https://doi.org/10.48670/moi-00021) · [서비스 라이선스](https://marine.copernicus.eu/user-corner/service-commitments-and-licence) · [공식 인용 및 재배포 안내](https://help.marine.copernicus.eu/en/articles/4444611-citing-copernicus-marine-products-and-services)
- **기상청 ASOS·해양기상부이** — 기상청 기상자료개방포털에서 받은 자료를 시간 결합·일평균 처리해 비교 그림과 요약 지표에 사용했다. 제공처는 출처 표시를 요구하며, 원자료 재배포 시 해당 자료의 공공누리 표시와 제3자 권리 조건을 확인해야 한다. ASOS 조회서비스는 공공누리 제1유형이며, 별도 해양기상관측 조회서비스에는 제3자 권리 표시도 있다. [기상청 포털 이용 안내](https://data.kma.go.kr/resources/contents/main/202001_member_join_process2.pdf#page=3) · [저작권 정책](https://data.kma.go.kr/cmmn/static/staticPage.do?page=pageCr) · [ASOS 조회서비스 조건](https://www.data.go.kr/data/15139432/openapi.do) · [해양기상관측 조회서비스 조건](https://www.data.go.kr/data/15043550/openapi.do)
- **지도 해안선** — Cartopy가 사용하는 Natural Earth 지도 자료는 퍼블릭 도메인이다. [Natural Earth 이용 조건](https://www.naturalearthdata.com/about/terms-of-use/)

### 환경 설치와 실행 순서

Windows PowerShell에서 프로젝트 루트를 작업 디렉터리로 사용한다. 원본 파일은 `data/raw/`에 준비한다. 스크립트가 저장 단계에서 `outputs/era5/`, `outputs/glorys12/` 및 `data/processed/`를 생성한다. Cartopy 해안선 캐시가 비어 있다면 최초 지도 실행 시 네트워크 연결이 필요하다.

```powershell
py -3.13 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt
# data/raw/에 위의 원본 파일 4개를 준비한 뒤 실행한다.
$env:MPLBACKEND = "Agg"
$ErrorActionPreference = "Stop"
foreach ($series in "era5_example_practice", "glorys12_example_practice") {
    Get-ChildItem "scripts/$series" -Filter "*.py" |
        Where-Object Name -Match '^\d{2}_' |
        Sort-Object Name |
        ForEach-Object {
            & $python $_.FullName
            if ($LASTEXITCODE -ne 0) { throw "실행 실패 ($($_.Name))" }
        }
}
```

| 실습 | 번호순 처리 흐름 |
| --- | --- |
| [ERA5](scripts/era5_example_practice/) | 01~02 자료 구조 확인·서울 격자 추출 → 03~05 파생변수 및 시계열·공간도 → 06 공간 보간 비교 → 07~08 ASOS 확인·시간 결합 → 09~10 지표 계산·시간대별 편향도 |
| [GLORYS12](scripts/glorys12_example_practice/) | 01 자료 구조 확인 → 02~03 표층 수온·염분·해류도 → 04~05 수직 단면·변화율 → 06~07 부이 확인·UTC 일평균 → 08~09 날짜 결합·지표 및 시계열 비교 |

### 재현성 확인

- 기존 ERA5 평가 보관본의 서울 기준점(37.5665°N, 126.9780°E)을 ASOS 108번 공식 좌표로 통일해 평가 CSV를 갱신했다. 두 좌표가 같은 최근접 격자에 대응해 최근접 지표는 동일했고, 선형 보간 지표는 갱신됐다.
- 원본만 준비한 임시 복사본에서도 번호가 붙은 스크립트 19개를 같은 순서로 실행했다. 스크립트가 산출물 폴더를 만들었고, 표층 염분 지도를 포함한 PNG 13개와 평가 CSV 두 개가 프로젝트 실행 결과와 일치했다.

## 한계 및 향후 계획

- 비교 기간은 서울 1주, 부이 2곳의 1개월이다. 시간대·지점별 차이를 다른 계절과 해역에도 적용하려면 기간과 관측 지점을 늘려야 한다. 격자 평균과 지점 관측의 대표성 차이, 도시 환경과 관측 조건의 영향은 여기서 따로 검증하지 않았다.
- 스크립트의 부이 좌표는 고정값이며 2024년 7월의 위치 이력과 수온 센서의 정확한 수심은 확인되지 않았다. GLORYS12 최상층의 잠재수온과 부이 실측 수온 간 차이를 좌표·수심 불일치, 격자 대표성 또는 재분석 자체의 편향 중 하나로 귀속하기 어렵다.
- 향후에는 평가에 사용한 자료의 동화 여부, 부이 위치 이력과 센서 수심, 관측 QC 정보를 확인하고 기간·지점을 확대해 재분석자료의 관측 일치도를 점검한다.
- Linux 실행 환경을 구축하고 Delft3D 입력 조건과 격자를 설정해 수치모델 직접 구동을 실습한다.
