# 체험단 지도 (campaign-map)

부천·인천 지역 체험단 캠페인을 실제 거리 지도(Leaflet + OpenStreetMap 타일)에서 한눈에 보는 정적 웹페이지입니다.

- `index.html` — 지도 UI (필터, 플랫폼 배지 핀, 클러스터, 하단 카드, 영역 내 목록, 현재 위치)
- `data.json` — 캠페인 목록 (공개 캠페인 정보만: 매장명·지역·플랫폼·채널·카카오 평점/리뷰수·제공내역·마감일·공개 캠페인 URL·매장 좌표)

## 데이터 갱신

`data.json`만 새 내용으로 덮어써서 커밋하면 지도에 바로 반영됩니다.

```json
{
  "updated": "2027-01-01",
  "count": 66,
  "items": [
    {
      "id": "...", "cat": "맛집", "plat": "강남맛집", "name": "매장명",
      "area": "부천", "areaDetail": "부천시", "addr": "주소",
      "ch": "블로그", "offer": "제공 내역", "rating": "카카오 4.5(12)",
      "due": "마감 1/4 · 발표 1/5", "period": "1/6~1/26", "limit": "조건",
      "comp": "모집 10명 · 신청 3명", "url": "https://...", "lat": 37.5, "lng": 126.7
    }
  ]
}
```

- 플랫폼(`plat`)별 색: 강남맛집 주황, 리뷰노트 초록, 포포몬 빨강, 디너의여왕 체리, 레뷰 보라
- 뷰티(`cat: "뷰티"`)는 핀에 분홍 테두리와 ✦ 표시

## 사용 라이브러리

Leaflet 1.9.4, Leaflet.markercluster 1.5.3 (jsDelivr CDN), OpenStreetMap 타일 — API 키·유료 서비스 없음.
