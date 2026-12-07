/*
 * 포트폴리오 데이터 — 매달 이 파일만 고치면 페이지 전체가 갱신돼요.
 *
 * sample: true  → 아직 실제 값이 아닌 "예시 값". 화면에 '예시' 표시가 붙어요.
 *                 실제 숫자를 넣으면 sample 줄을 지우거나 false로 바꾸세요.
 */
window.SITE = {
  asOf: "2026. 12. 07.",
  contactEmail: "leenk0310@naver.com",

  /* 상위노출 기록 수 (캡처 + 아카이브). 캡처를 추가하면 자동으로 늘어나요. */

  blogs: [
    {
      id: "travel24bella",
      name: "감자의 여행정보",
      color: "#6c8bb5",   // 대표색 (막대·점)
      ink: "#4a6a96",     // 글자용 진한 색
      soft: "#eaf0f7",    // 칩 배경
      identity: "숙소 고르기부터 비용까지, 실속 여행 정보",
      tags: ["국내숙소", "가족여행", "해외여행", "여행경비"],
      views: 154088,      // 누적 방문자 (블로그 홈 '전체', 2026.12.01)
      posts: 275,         // 전체글
      neighbors: 1064,    // 이웃
      featured: [
        { type: "입장권/티켓", title: "부산 요트투어 6곳 비교하고 결국 여기로 예약한 이유", url: "https://blog.naver.com/travel24bella/224295127175" },
        { type: "호텔", title: "토론토 나이아가라 당일치기 비추 이유, 나이아가라뷰 호텔 추천", url: "https://blog.naver.com/travel24bella/224345354415" },
        { type: "여행경비", title: "800원대 엔 환율, 지금 가장 저렴한 항공권은?", url: "https://blog.naver.com/travel24bella/224397895252" },
        { type: "풀빌라/펜션", title: "단양 풀빌라 10만원 언더? 펜션 꽃마리 객실 상세후기", url: "https://blog.naver.com/travel24bella/224426486128" },
        { type: "아이와 여행", title: "이월드 연간회원권 vs 자유이용권, 6살 아이랑 가 봤더니", url: "https://blog.naver.com/travel24bella/224469638752" },
        { type: "맛집", title: "동성로 비아나폴리, 대구 나폴리피자 제대로 하는 곳", url: "https://blog.naver.com/travel24bella/224439304271", capture: "daegu-napoli" }
      ]
    },
    {
      id: "leenk0310",
      name: "담요펭귄의 취미로그",
      color: "#2c3e66",   // 대표색 (막대·점)
      ink: "#2c3e66",     // 글자용 진한 색
      soft: "#e7eaf2",    // 칩 배경
      identity: "직접 해보고 맡아보는 라이프스타일 리뷰",
      tags: ["니치향수", "뷰티시술", "부천맛집", "홍대데이트"],
      views: 210514,
      posts: 577,
      neighbors: 2741,
      featured: [
        { type: "뷰티", title: "신사 올타이트리프팅 2회차 후기와 유지기간", url: "https://blog.naver.com/leenk0310/224313813293" },
        { type: "향수", title: "프레데릭말 뮤스크라바줴 솔직 시향기", url: "https://blog.naver.com/leenk0310/224394309210" },
        { type: "맛집", title: "범계역 찐맛집 맛나제과 안양 버터떡", url: "https://blog.naver.com/leenk0310/224217163394", capture: "beomgye-buttertteok" },
        { type: "체험/클래스", title: "홍대향수공방 우묘상점에서 가을향수 만들기", url: "https://blog.naver.com/leenk0310/224409389451" }
      ]
    },
    {
      id: "nglowphoto",
      name: "쭈딩쓰",
      color: "#d96c3f",   // 대표색 (막대·점)
      ink: "#a84a24",     // 글자용 진한 색
      soft: "#faeae2",    // 칩 배경
      identity: "결혼준비부터 시술·수술까지, 직접 겪고 쓴 실전 후기",
      tags: ["웨딩홀", "신부관리", "시술후기", "신혼가전"],
      views: 22624,
      posts: 59,
      neighbors: 1691,
      featured: [
        { type: "웨딩홀", title: "2025 결혼식 식대 평균, 웨딩홀투어 견적비교 양식", url: "https://blog.naver.com/nglowphoto/223718121515" },
        { type: "수술 후기", title: "편도부분절제술 수술 당일, 당일 입퇴원까지 생생 후기", url: "https://blog.naver.com/nglowphoto/224448463716", badge: "인기 시리즈 4편" },
        // 팔 지방흡입 2편: 224132117220(26.01.02, 누적 533) · 224192024364(26.02.23, 누적 1,016, 26년 9월 296회로 계속 증가) — 2026.11.30 글 통계 기준
        { type: "시술", title: "지방흡입은 다이어트랑 다르다던데.. 팔 지방흡입 후기", url: "https://blog.naver.com/nglowphoto/224192024364", badge: "누적 1,000회+ · 꾸준한 유입" },
        { type: "신부관리", title: "울쎄라 300샷, 결혼 전 언제 맞아야 할까?", url: "https://blog.naver.com/nglowphoto/224148689054" },
        { type: "가전", title: "신혼집 필수가전 4대 이모님 다 필요할까?", url: "https://blog.naver.com/nglowphoto/224149995611" },
        { type: "트렌드/맛집", title: "청라 코스트코 피스타치오 재고 가격 현황", url: "https://blog.naver.com/nglowphoto/224149888506", capture: "cheongna-costco-pistachio" }
      ]
    }
  ],

  /* 트렌드 선점 사례 — 유행 키워드를 빠르게 잡아 시리즈로 쓰고 상위노출까지 간 기록 */
  trends: [
    {
      name: "두쫀쿠",
      blog: "nglowphoto",
      summary: "3일 동안 7편을 몰아 쓰고, 발행 당일 검색 1페이지에 올랐어요",
      stats: [{ k: "시리즈", v: "8편" }, { k: "첫 3일", v: "7편" }, { k: "상위노출", v: "발행 당일" }],
      steps: [
        { date: "01.15", text: "부천 두쫀쿠 맛집 모음 · 단면 비교", url: "https://blog.naver.com/nglowphoto/224147998001" },
        { date: "01.16", text: "부천 피스타치오 파는 곳 · 칼로리 정리", url: "https://blog.naver.com/nglowphoto/224148837046" },
        { date: "01.17", text: "청라 코스트코 피스타치오 재고·가격 현황", url: "https://blog.naver.com/nglowphoto/224149888506" },
        { date: "01.17", text: "'청라 코스트코 피스타치오' 검색 1페이지", capture: "cheongna-costco-pistachio", hit: true }
      ]
    },
    {
      name: "버터떡",
      blog: "leenk0310",
      summary: "\"두쫀쿠보다 빠른 유행?\"으로 먼저 정리하고, 6일 만에 지역 키워드 1페이지에 올랐어요",
      stats: [{ k: "시리즈", v: "4편" }, { k: "첫 글", v: "03.14" }, { k: "상위노출", v: "6일 만에" }],
      steps: [
        { date: "03.14", text: "부천 버터떡 파는 카페 6곳 정리", url: "https://blog.naver.com/leenk0310/224216268220" },
        { date: "03.15", text: "범계역 찐맛집 맛나제과 후기", url: "https://blog.naver.com/leenk0310/224217163394" },
        { date: "03.21", text: "'범계역 버터떡' 검색 1페이지", capture: "beomgye-buttertteok", hit: true },
        { date: "03.27", text: "부천 옹스옹스 · 04.13 크리드나인으로 시리즈 확장", url: "https://blog.naver.com/leenk0310/224231616162" }
      ]
    },
    {
      name: "여름 물놀이",
      kind: "시즌",
      blog: "travel24bella",
      // 숫자 출처: travel24bella 블로그 통계 > 조회수 순위(월간), 화면에 보인 순위까지만 합산
      summary: "성수기 한 달 전에 제주 바다수영 글을 먼저 써서, 2025년 6~8월 물놀이 글이 1만 회 넘게 읽혔어요. 이듬해 여름에도 다시 찾아와요",
      stats: [{ k: "발행 시점", v: "시즌 1달 전" }, { k: "25년 6~8월", v: "11,002회" }, { k: "최고 월 조회", v: "2,612회" }],
      steps: [
        { date: "25.05", text: "제주 바다수영 수온·스노쿨링 명소 정리 (5월 6일·9일)" },
        { date: "25.06", text: "제주 스노쿨링 명소 · 6월 한 달 1,658회", peak: true },
        { date: "25.07", text: "양평 블룸비스타 수영장 · 7월 한 달 2,612회", peak: true },
        { date: "26.07", text: "'제주 누에베 풀빌라' 발행 당일 검색 1페이지", capture: "kw-20260721-c51be3", hit: true },
        { date: "26.08", text: "1년 전 물놀이 글이 다시 순위권 · 스노쿨링 글 8월 248회" }
      ]
    },
    {
      name: "삿포로 쇼핑리스트",
      kind: "홈판",
      blog: "travel24bella",
      // 숫자 출처: travel24bella 블로그 통계 > 조회수 순위(월간) 2026년 8·9월. 유입 대부분이 네이버 홈판(메인 피드)
      summary: "여행 직후 만족템·후회템을 바로 정리한 글이 네이버 홈판에 올라, 검색보다 메인 피드 유입으로 한 달 3,189회 읽혔어요",
      stats: [{ k: "주 유입", v: "홈판" }, { k: "8~9월 조회", v: "5,115회" }, { k: "최고 월 조회", v: "3,189회" }],
      steps: [
        { date: "08.02", text: "삿포로 가라쿠 스프카레 웨이팅 줄이는 꿀팁", url: "https://blog.naver.com/travel24bella/224365966246" },
        { date: "08.16", text: "삿포로 유바리멜론 말고 이것도 살껄 · 쇼핑리스트", url: "https://blog.naver.com/travel24bella/224380356579" },
        { date: "08.26", text: "후쿠오카 쇼핑리스트 만족템·후회템으로 확장", url: "https://blog.naver.com/travel24bella/224391172536" },
        { date: "8월", text: "홈판 노출 · 발행 보름 만에 1,926회", peak: true },
        { date: "9월", text: "한 달 3,189회 · 블로그 월간 1위", peak: true }
      ]
    }
  ],

  /* 협업 안내 — 실제로 지킬 수 있는 조건만 적어요.
   * 지금은 숨겨져 있고, 단가 안내(pricing)를 추가하면 함께 화면에 나와요. */
  terms: [
    { k: "발행 일정", v: "제품 수령 후 10일 이내", note: "발행 시기는 협의할 수 있어요" },
    { k: "기본 분량", v: "1,500자 이상", note: "직접 체험한 내용으로 작성해요" },
    { k: "게시 유지", v: "6개월", note: "발행 후 6개월 동안 유지해요" }
  ],

  /* CPA 판매 성과
   * 네이버 쇼핑커넥트는 어필리에이트 운영정책(2.3 "어필리에이트에서 제공하는 통계 지표는 외부 공개 금지")에 따라
   * 금액·주문·클릭·전환율 어떤 숫자도 이 파일이나 합계에 넣지 않아요. 쿠팡 파트너스도 같은 이유로 제외해요.
   * → 합계·주문은 마이리얼트립 + 세시간전만 더한 값이라 "이상/+"로 표시해요.
   *
   * totalSales: 공개 가능한 플랫폼 누적 판매금액 합계(원), orders: 같은 플랫폼 주문 수
   *
   * 2026.12.01 기준 계산 근거 (tools/sales.py가 자동으로 써요):
   *  - 마이리얼트립: 주문일괄다운 2024.10~2026.11.25 (469행), 환불 반영 순판매금액 42,916,827원 · 환불 안 된 예약 251건
   *  - 세시간전: 예상 수익 현황 90건 중 정상 82건, 판매금액 합 4,528,713원 · 클릭 1,358 → 전환율 6.0%
   *  - 합계 47,445,540원 · 주문 333건 · 주문 1건당 평균 약 14만 원 */
  cpa: {
    totalSales: 47445540,
    atLeast: true,
    orders: 333,
    topCategories: ["숙소", "투어"],   // 마이리얼트립 판매금액 기준: 숙소 2,879만 · 투어 705만 · 티켓 434만
    asOf: "2026. 12. 01.",
    /* sales: 플랫폼별 누적 판매금액(원) → "누적 ○○만 원"으로 보여요. salesAtLeast: true 이면 끝에 "+"
     * sales가 없으면 note 글자를 그대로 보여요.
     * rate: 전환율(%) — 넣으면 금액에 커서를 올렸을 때(모바일은 누르면) 전환율로 바뀌어요. 클릭 수를 아는 곳만.
     * rateMissing: true → 커서를 올리면 '전환율 데이터 없음'으로 보여요. */
    platforms: [
      { name: "마이리얼트립", sales: 42916827, rateMissing: true },   // 주문일괄다운 전체 기간, 환불 반영 · 클릭 수가 안 나와서 전환율 "데이터 없음"
      { name: "세시간전", sales: 4528713, rate: 6.0 },   // 정상 82건 합계 · 전환율 82 ÷ 클릭 1,358
      { name: "네이버 쇼핑커넥트", note: "규정상 수치 공개 불가" },
      { name: "쿠팡 파트너스", note: "규정상 수치 공개 불가" }   // 합계에는 안 넣음 → atLeast
    ]
  },

  /* 상위노출 캡처: assets/captures/<slug>-p<쪽>.jpg, 원본 PDF: assets/pdfs/<slug>.pdf */
  captures: [
    {
      "slug": "kw-20261207-e7252f",
      "keyword": "오사카 공항 근처 호텔",
      "blog": "travel24bella",
      "title": "오사카 호텔 난바역 근처 주의.. 공항 가기 좋은 숙소는 따로 있다! 5만원대 닛폰바시 크리스탈 호텔 후기",
      "postUrl": "https://blog.naver.com/travel24bella/224506441493",
      "postDate": "2026.12.06",
      "captured": "2026. 12. 07. 00:49",
      "pages": [
        1,
        2
      ],
      "note": "",
      "source": "오사카 공항 근처 호텔 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20261207-e7252f-thumb.jpg"
    },
    {
      "slug": "kw-20261207-743ec2",
      "keyword": "간사이 공항근처 가성비 숙소",
      "blog": "travel24bella",
      "title": "오사카 호텔 난바역 근처 주의.. 공항 가기 좋은 숙소는 따로 있다! 5만원대 닛폰바시 크리스탈 호텔 후기",
      "postUrl": "https://blog.naver.com/travel24bella/224506441493",
      "postDate": "2026.12.06",
      "captured": "2026. 12. 07. 00:48",
      "pages": [
        1
      ],
      "note": "",
      "source": "간사이 공항근처 가성비 숙소 PC' _ 네이버 검색.pdf",
      "views": [
        {
          "label": "PC",
          "slug": "kw-20261207-743ec2",
          "pages": [
            1
          ],
          "captured": "2026. 12. 07. 00:48",
          "source": "간사이 공항근처 가성비 숙소 PC' _ 네이버 검색.pdf"
        },
        {
          "label": "모바일",
          "slug": "kw-20261207-743ec2-m",
          "pages": [
            1,
            2
          ],
          "captured": "2026. 12. 07. 00:47",
          "source": "간사이 공항근처 가성비 숙소 _ 네이버 검색.pdf"
        }
      ],
      "thumb": "assets/captures/kw-20261207-743ec2-thumb.jpg"
    },
    {
      "slug": "kw-20261207-3e0932",
      "keyword": "간사이공항 우메다 리무진",
      "blog": "travel24bella",
      "title": "간사이공항 우메다 리무진 1800엔 다 내고 타? 미리 예매만 하고 8500원에 환승 없이 편하게 가는 법",
      "postUrl": "https://blog.naver.com/travel24bella/224506282952",
      "postDate": "2026.12.06",
      "captured": "2026. 12. 07. 00:42",
      "pages": [
        1,
        4
      ],
      "note": "",
      "source": "간사이공항 우메다 리무진 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20261207-3e0932-thumb.jpg"
    },
    {
      "slug": "kw-20261207-a5f452",
      "keyword": "간사이공항 우메다",
      "blog": "travel24bella",
      "title": "간사이공항 우메다 리무진 1800엔 다 내고 타? 미리 예매만 하고 8500원에 환승 없이 편하게 가는 법",
      "postUrl": "https://blog.naver.com/travel24bella/224506282952",
      "postDate": "2026.12.06",
      "captured": "2026. 12. 07. 00:41",
      "pages": [
        1,
        5
      ],
      "note": "",
      "source": "간사이공항 우메다 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20261207-a5f452-thumb.jpg"
    },
    {
      "slug": "kw-20261207-098948",
      "keyword": "오사카공항 리무진",
      "blog": "travel24bella",
      "title": "간사이공항 우메다 리무진 1800엔 다 내고 타? 미리 예매만 하고 8500원에 환승 없이 편하게 가는 법",
      "postUrl": "https://blog.naver.com/travel24bella/224506282952",
      "postDate": "2026.12.06",
      "captured": "2026. 12. 07. 00:41",
      "pages": [
        1,
        6
      ],
      "note": "",
      "source": "오사카공항 리무진 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20261207-098948-thumb.jpg"
    },
    {
      "slug": "kw-20261207-1e6caf",
      "keyword": "오사카공항 우메다",
      "blog": "travel24bella",
      "title": "간사이공항 우메다 리무진 1800엔 다 내고 타? 미리 예매만 하고 8500원에 환승 없이 편하게 가는 법",
      "postUrl": "https://blog.naver.com/travel24bella/224506282952",
      "postDate": "2026.12.06",
      "captured": "2026. 12. 07. 00:41",
      "pages": [
        1,
        3
      ],
      "note": "",
      "source": "오사카공항 우메다 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20261207-1e6caf-thumb.jpg"
    },
    {
      "slug": "daegu-napoli",
      "keyword": "대구 나폴리피자",
      "blog": "travel24bella",
      "title": "동성로 맛집 비아나폴리, 대구 나폴리피자 제대로 하는 곳",
      "postUrl": "https://blog.naver.com/travel24bella/224439304271",
      "postDate": "2026.10.12",
      "captured": "2026. 10. 20. 02:12",
      "pages": [
        1,
        3
      ],
      "note": "",
      "thumb": "assets/captures/daegu-napoli-thumb.jpg"
    },
    {
      "slug": "kw-20260802-656aa8",
      "keyword": "포틱스 미니a",
      "blog": "leenk0310",
      "title": "포틱스 미니 A, SNS 휩쓴 핫슈커버 위 초소형 조명 정체",
      "postUrl": "https://blog.naver.com/leenk0310/224365085909",
      "postDate": "2026.08.01",
      "captured": "2026. 08. 02. 23:42",
      "pages": [
        1,
        2
      ],
      "note": "",
      "source": "포틱스 미니a _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20260802-656aa8-thumb.jpg"
    },
    {
      "slug": "kw-20260721-c51be3",
      "keyword": "제주 누에베 풀빌라",
      "blog": "travel24bella",
      "title": "제주 누에베 풀빌라, 깊은 수심에 밤수영까지 가능? 물친자 수친자들 여기 모여라!",
      "postUrl": "https://blog.naver.com/travel24bella/224352690767",
      "postDate": "2026.07.21",
      "captured": "2026. 07. 21. 15:19",
      "pages": [
        1,
        2
      ],
      "note": "",
      "source": "제주 누에베 풀빌라 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20260721-c51be3-thumb.jpg"
    },
    {
      "slug": "kw-20260618-8b8d7a",
      "keyword": "부산 요트투어",
      "blog": "travel24bella",
      "title": "부산 요트투어 업체 왜 이렇게 많아? 6곳 비교하고 결국 여기로 예약한 이유",
      "postUrl": "https://blog.naver.com/travel24bella/224295127175",
      "postDate": "2026.05.24",
      "captured": "2026. 06. 18. 01:27",
      "pages": [
        1
      ],
      "note": "",
      "source": "부산 요트투어 _ 네이버 블로그검색.pdf",
      "thumb": "assets/captures/kw-20260618-8b8d7a-thumb.jpg"
    },
    {
      "slug": "beomgye-buttertteok",
      "keyword": "범계역 버터떡",
      "blog": "leenk0310",
      "title": "안양 버터떡 먹어보고 놀란 이유.. 범계역에서 찾은 찐맛집 맛나제과",
      "postUrl": "https://blog.naver.com/leenk0310/224217163394",
      "postDate": "2026.03.15",
      "captured": "2026. 03. 21. 00:49",
      "pages": [
        1
      ],
      "note": "",
      "thumb": "assets/captures/beomgye-buttertteok-thumb.jpg",
      "views": [
        {
          "slug": "beomgye-buttertteok",
          "pages": [
            1
          ],
          "captured": "2026. 03. 21. 00:49",
          "source": "",
          "label": "PC"
        },
        {
          "label": "모바일",
          "slug": "beomgye-buttertteok-m",
          "pages": [
            1
          ],
          "captured": "2026. 03. 21. 00:48",
          "source": "범계역 버터떡 _ 네이버 블로그검색.pdf"
        }
      ]
    },
    {
      "slug": "nutty-blue",
      "keyword": "너티블루",
      "blog": "leenk0310",
      "title": "부천 심곡동 너티블루 디저트 맛있어서 2시간 있다 온 부천역카페",
      "postUrl": "https://blog.naver.com/leenk0310/224188684221",
      "postDate": "2026.02.19",
      "captured": "2026. 02. 20.경",
      "pages": [
        1,
        4,
        5
      ],
      "note": "",
      "views": [
        {
          "slug": "nutty-blue",
          "pages": [
            1,
            4,
            5
          ],
          "captured": "2026. 02. 20.경",
          "source": "",
          "label": "PC"
        },
        {
          "label": "모바일",
          "slug": "nutty-blue-m",
          "pages": [
            1,
            2
          ],
          "captured": "2026. 02. 20. 11:47",
          "source": "너티블루 _ 네이버 검색 모바일.pdf"
        }
      ],
      "noThumb": true
    },
    {
      "slug": "kw-20260220-92cc2e",
      "keyword": "심곡동 카페",
      "blog": "leenk0310",
      "title": "부천 심곡동 너티블루 디저트 맛있어서 2시간 있다 온 부천역카페",
      "postUrl": "https://blog.naver.com/leenk0310/224188684221",
      "postDate": "2026.02.19",
      "captured": "2026. 02. 20. 11:24",
      "pages": [
        1,
        4
      ],
      "note": "",
      "source": "심곡동 카페 _ 네이버 검색.pdf",
      "views": [
        {
          "label": "PC",
          "slug": "kw-20260220-92cc2e",
          "pages": [
            1,
            4
          ],
          "captured": "2026. 02. 20. 11:24",
          "source": "심곡동 카페 _ 네이버 검색.pdf"
        },
        {
          "label": "모바일",
          "slug": "kw-20260220-92cc2e-m",
          "pages": [
            1,
            2
          ],
          "captured": "2026. 02. 20. 11:25",
          "source": "심곡동 카페 _ 네이버 검색 모바일.pdf"
        }
      ],
      "thumb": "assets/captures/kw-20260220-92cc2e-thumb.jpg"
    },
    {
      "slug": "cheongna-costco-pistachio",
      "keyword": "청라 코스트코 피스타치오",
      "blog": "nglowphoto",
      "title": "청라 코스트코 피스타치오 재고 가격 현황 두쫀쿠 사장님들을 위한 정보공유",
      "postUrl": "https://blog.naver.com/nglowphoto/224149888506",
      "postDate": "2026.01.17",
      "captured": "2026. 01. 17. 16:51",
      "pages": [
        1,
        3
      ],
      "note": "",
      "thumb": "assets/captures/cheongna-costco-pistachio-thumb.jpg"
    },
    {
      "slug": "kw-20251223-bf68d6",
      "keyword": "디스틸러리 디스트릭트",
      "blog": "travel24bella",
      "title": "2025 토론토 크리스마스 마켓 일정과 입장료 무료입장 방법 디스틸러리 디스트릭트 정보 정리",
      "postUrl": "https://blog.naver.com/travel24bella/224118751737",
      "postDate": "2025.12.22",
      "captured": "2025. 12. 23. 17:56",
      "pages": [
        1,
        3
      ],
      "note": "",
      "source": "디스틸러리 디스트릭트 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251223-bf68d6-thumb.jpg"
    },
    {
      "slug": "kw-20251223-276afb",
      "keyword": "토론토 크리스마스 마켓 일정",
      "blog": "travel24bella",
      "title": "2025 토론토 크리스마스 마켓 일정과 입장료 무료입장 방법 디스틸러리 디스트릭트 정보 정리",
      "postUrl": "https://blog.naver.com/travel24bella/224118751737",
      "postDate": "2025.12.22",
      "captured": "2025. 12. 23. 17:56",
      "pages": [
        1
      ],
      "note": "",
      "source": "토론토 크리스마스 마켓 일정 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251223-276afb-thumb.jpg"
    },
    {
      "slug": "kw-20251223-09c134",
      "keyword": "토론토 크리스마스 마켓",
      "blog": "travel24bella",
      "title": "2025 토론토 크리스마스 마켓 일정과 입장료 무료입장 방법 디스틸러리 디스트릭트 정보 정리",
      "postUrl": "https://blog.naver.com/travel24bella/224118751737",
      "postDate": "2025.12.22",
      "captured": "2025. 12. 23. 17:55",
      "pages": [
        1
      ],
      "note": "",
      "source": "토론토 크리스마스 마켓 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251223-09c134-thumb.jpg"
    },
    {
      "slug": "kw-20251222-ed9bad",
      "keyword": "서울대 금속공예전공 선물전",
      "blog": "travel24bella",
      "title": "서울대 도예전만 알았다면 놓치는 서울대 금속공예전 선물전 익선동 데이트로 졸업전시 방문",
      "postUrl": "https://blog.naver.com/travel24bella/224117578975",
      "postDate": "2025.12.21",
      "captured": "2025. 12. 22. 09:22",
      "pages": [
        1
      ],
      "note": "",
      "source": "서울대 금속공예전공 선물전 _ 네이버 블로그검색.pdf",
      "thumb": "assets/captures/kw-20251222-ed9bad-thumb.jpg"
    },
    {
      "slug": "kw-20251222-6323d4",
      "keyword": "서울대학교 금속공예전공 선물전",
      "blog": "travel24bella",
      "title": "서울대 도예전만 알았다면 놓치는 서울대 금속공예전 선물전 익선동 데이트로 졸업전시 방문",
      "postUrl": "https://blog.naver.com/travel24bella/224117578975",
      "postDate": "2025.12.21",
      "captured": "2025. 12. 22. 09:21",
      "pages": [
        1
      ],
      "note": "",
      "source": "서울대학교 금속공예전공 선물전 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251222-6323d4-thumb.jpg"
    },
    {
      "slug": "kw-20251222-55c451",
      "keyword": "샌프란시스코 공항 짐보관",
      "blog": "travel24bella",
      "title": "샌프란시스코 공항 짐보관 코인락커 캐리어 보관 3달러로 해결한 방법",
      "postUrl": "https://blog.naver.com/travel24bella/224117795698",
      "postDate": "2025.12.21",
      "captured": "2025. 12. 22. 09:19",
      "pages": [
        1
      ],
      "note": "",
      "source": "샌프란시스코 공항 짐보관 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251222-55c451-thumb.jpg"
    },
    {
      "slug": "kw-20251222-f7dd53",
      "keyword": "샌프란시스코 공항 캐리어",
      "blog": "travel24bella",
      "title": "샌프란시스코 공항 짐보관 코인락커 캐리어 보관 3달러로 해결한 방법",
      "postUrl": "https://blog.naver.com/travel24bella/224117795698",
      "postDate": "2025.12.21",
      "captured": "2025. 12. 22. 09:19",
      "pages": [
        1,
        2
      ],
      "note": "",
      "source": "샌프란시스코 공항 캐리어 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251222-f7dd53-thumb.jpg"
    },
    {
      "slug": "kw-20251222-7ad98d",
      "keyword": "샌프란시스코 공항 코인락커",
      "blog": "travel24bella",
      "title": "샌프란시스코 공항 짐보관 코인락커 캐리어 보관 3달러로 해결한 방법",
      "postUrl": "https://blog.naver.com/travel24bella/224117795698",
      "postDate": "2025.12.21",
      "captured": "2025. 12. 22. 09:19",
      "pages": [
        1,
        2
      ],
      "note": "",
      "source": "샌프란시스코 공항 코인락커 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251222-7ad98d-thumb.jpg"
    },
    {
      "slug": "kw-20251127-d5744c",
      "keyword": "나이아가라폭포 데이투어",
      "blog": "travel24bella",
      "title": "나이아가라폭포 데이투어",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 11. 27. 13:08",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "나이아가라폭포 데이투어 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251127-d5744c-thumb.jpg"
    },
    {
      "slug": "kw-20251127-5751dd",
      "keyword": "나이아가라폭포 토론토출발",
      "blog": "travel24bella",
      "title": "나이아가라폭포 토론토출발",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 11. 27. 13:08",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "나이아가라폭포 토론토출발 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251127-5751dd-thumb.jpg"
    },
    {
      "slug": "kw-20251127-5fbdc9",
      "keyword": "나이아가라폭포 한인투어",
      "blog": "travel24bella",
      "title": "나이아가라폭포 한인투어",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 11. 27. 13:08",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "나이아가라폭포 한인투어 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251127-5fbdc9-thumb.jpg"
    },
    {
      "slug": "kw-20251124-8127d4",
      "keyword": "미국 캐나다 칸쿤 이심",
      "blog": "travel24bella",
      "title": "미국 캐나다 칸쿤 이심",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 11. 24. 22:04",
      "pages": [
        1,
        2
      ],
      "note": "글 링크 확인 필요",
      "source": "미국 캐나다 칸쿤 이심 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251124-8127d4-thumb.jpg"
    },
    {
      "slug": "kw-20251114-dee0f7",
      "keyword": "본식 dvd 비교",
      "blog": "leenk0310",
      "title": "본식 dvd 비교",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 11. 14. 00:35",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "본식 dvd 비교 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251114-dee0f7-thumb.jpg"
    },
    {
      "slug": "bonsik-dvd",
      "keyword": "본식 DVD 가성비",
      "blog": "leenk0310",
      "title": "본식 dvd 하이라이트필름 추천인 어두운홀 광명무역센터컨벤션 가성비 업체 8개 비교 꿀팁",
      "postUrl": "https://blog.naver.com/leenk0310/224075217398",
      "postDate": "2025.11.13",
      "captured": "2025. 11. 14. 00:34",
      "pages": [
        1,
        2
      ],
      "note": "",
      "thumb": "assets/captures/bonsik-dvd-thumb.jpg"
    },
    {
      "slug": "kw-20251114-17a6d8",
      "keyword": "하이라이트필름 추천인",
      "blog": "leenk0310",
      "title": "하이라이트필름 추천인",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 11. 14. 00:32",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "하이라이트필름 추천인 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251114-17a6d8-thumb.jpg"
    },
    {
      "slug": "kw-20251011-ea99a2",
      "keyword": "벨킨 프라이버시 필름",
      "blog": "travel24bella",
      "title": "벨킨 프라이버시 필름",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 10. 11. 23:23",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "벨킨 프라이버시 필름 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251011-ea99a2-thumb.jpg"
    },
    {
      "slug": "kw-20251011-dc094f",
      "keyword": "아이폰 16 프라이버시필름",
      "blog": "travel24bella",
      "title": "아이폰 16 프라이버시필름",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 10. 11. 23:18",
      "pages": [
        1,
        2
      ],
      "note": "글 링크 확인 필요",
      "source": "아이폰 16 프라이버시필름 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251011-dc094f-thumb.jpg"
    },
    {
      "slug": "kw-20251011-f732f3",
      "keyword": "벨킨 프라이버시 강화유리",
      "blog": "travel24bella",
      "title": "벨킨 프라이버시 강화유리",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 10. 11. 23:17",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "벨킨 프라이버시 강화유리 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20251011-f732f3-thumb.jpg"
    },
    {
      "slug": "belkin-privacy",
      "keyword": "벨킨 프라이버시",
      "blog": "travel24bella",
      "title": "벨킨 프라이버시 강화유리필름으로 여행지에서도 아이폰 16 프로 지키기",
      "postUrl": "https://blog.naver.com/travel24bella/224037993474",
      "postDate": "2025.10.11",
      "captured": "2025. 10. 11. 23:16",
      "pages": [
        1,
        2
      ],
      "note": "",
      "thumb": "assets/captures/belkin-privacy-thumb.jpg"
    },
    {
      "slug": "kw-20250923-ea494f",
      "keyword": "몬주익 분수쇼 일정",
      "blog": "travel24bella",
      "title": "몬주익 분수쇼 일정",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 23. 20:31",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "몬주익 분수쇼 일정 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250923-ea494f-thumb.jpg"
    },
    {
      "slug": "kw-20250923-c03ba3",
      "keyword": "몬주익 분수쇼 10월",
      "blog": "travel24bella",
      "title": "몬주익 분수쇼 10월",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 23. 20:30",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "몬주익 분수쇼 10월 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250923-c03ba3-thumb.jpg"
    },
    {
      "slug": "kw-20250923-f2f1de",
      "keyword": "몬주익 분수쇼 시간",
      "blog": "travel24bella",
      "title": "몬주익 분수쇼 시간",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 23. 20:30",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "몬주익 분수쇼 시간 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250923-f2f1de-thumb.jpg"
    },
    {
      "slug": "kw-20250923-6c5399",
      "keyword": "몬주익 분수",
      "blog": "travel24bella",
      "title": "몬주익 분수",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 23. 20:29",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "몬주익 분수 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250923-6c5399-thumb.jpg"
    },
    {
      "slug": "kw-20250923-9fa755",
      "keyword": "몬주익분수쇼",
      "blog": "travel24bella",
      "title": "몬주익분수쇼",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 23. 20:27",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "몬주익분수쇼 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250923-9fa755-thumb.jpg"
    },
    {
      "slug": "kw-20250922-4ca737",
      "keyword": "대한항공 도시별 적립 마일리지표",
      "blog": "travel24bella",
      "title": "대한항공 도시별 적립 마일리지표",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 22. 21:13",
      "pages": [
        1,
        2
      ],
      "note": "글 링크 확인 필요",
      "source": "대한항공 도시별 적립 마일리지표 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250922-4ca737-thumb.jpg"
    },
    {
      "slug": "kw-20250922-43da79",
      "keyword": "광명무역센터컨벤션 뷔페",
      "blog": "leenk0310",
      "title": "광명무역센터컨벤션 뷔페",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 22. 21:03",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "광명무역센터컨벤션 뷔페 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250922-43da79-thumb.jpg"
    },
    {
      "slug": "kw-20250922-3177de",
      "keyword": "광명무역센터컨벤션 시식",
      "blog": "leenk0310",
      "title": "광명무역센터컨벤션 시식",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 22. 14:52",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "광명무역센터컨벤션 시식 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250922-3177de-thumb.jpg"
    },
    {
      "slug": "kw-20250921-0dfb34",
      "keyword": "대청도",
      "blog": "travel24bella",
      "title": "대청도",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 21. 00:25",
      "pages": [
        1,
        2
      ],
      "note": "글 링크 확인 필요",
      "source": "대청도 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250921-0dfb34-thumb.jpg"
    },
    {
      "slug": "kw-20250921-2080be",
      "keyword": "대청도 여행 숙소",
      "blog": "travel24bella",
      "title": "대청도 여행 숙소",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 21. 00:24",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "대청도 여행 숙소 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250921-2080be-thumb.jpg"
    },
    {
      "slug": "samkim-egg-shot",
      "keyword": "샘킴의원 달걀주사",
      "blog": "leenk0310",
      "title": "샘킴의원 비너스 달걀주사 이중턱 빼는법 붓기 얼마나?",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 18. 15:42",
      "pages": [
        1,
        2
      ],
      "note": "지금은 블로그에서 글을 볼 수 없어요(비공개·삭제).",
      "thumb": "assets/captures/samkim-egg-shot-thumb.jpg"
    },
    {
      "slug": "kw-20250918-47682b",
      "keyword": "달걀주사",
      "blog": "leenk0310",
      "title": "달걀주사",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 18. 15:42",
      "pages": [
        1,
        2
      ],
      "note": "글 링크 확인 필요",
      "source": "달걀주사 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250918-47682b-thumb.jpg"
    },
    {
      "slug": "samkim-clinic",
      "keyword": "샘킴의원",
      "blog": "leenk0310",
      "title": "샘킴의원 비너스 달걀주사 이중턱 빼는법 붓기 얼마나?",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 09. 18. 15:41",
      "pages": [
        1,
        2
      ],
      "note": "지금은 블로그에서 글을 볼 수 없어요(비공개·삭제).",
      "thumb": "assets/captures/samkim-clinic-thumb.jpg"
    },
    {
      "slug": "kw-20250830-923876",
      "keyword": "셀하 입장권",
      "blog": "travel24bella",
      "title": "셀하 입장권",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 30. 01:52",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "셀하 입장권 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250830-923876-thumb.jpg"
    },
    {
      "slug": "kw-20250830-e03ea1",
      "keyword": "셀하 할인",
      "blog": "travel24bella",
      "title": "셀하 할인",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 30. 01:52",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "셀하 할인 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250830-e03ea1-thumb.jpg"
    },
    {
      "slug": "kw-20250830-c670a6",
      "keyword": "스칼렛아르떼 칵테일",
      "blog": "travel24bella",
      "title": "스칼렛아르떼 칵테일",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 30. 01:51",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "스칼렛아르떼 칵테일 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250830-c670a6-thumb.jpg"
    },
    {
      "slug": "kw-20250825-cd2eb0",
      "keyword": "셀하입장권 할인",
      "blog": "travel24bella",
      "title": "셀하입장권 할인",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 25. 15:05",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "셀하입장권 할인 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250825-cd2eb0-thumb.jpg"
    },
    {
      "slug": "kw-20250821-b8caa8",
      "keyword": "스칼렛아르떼 가든뷰 리버뷰",
      "blog": "travel24bella",
      "title": "스칼렛아르떼 가든뷰 리버뷰",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 21. 20:57",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "스칼렛아르떼 가든뷰 리버뷰 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250821-b8caa8-thumb.jpg"
    },
    {
      "slug": "kw-20250821-21af3b",
      "keyword": "스칼렛아르떼 아티스타스동",
      "blog": "travel24bella",
      "title": "스칼렛아르떼 아티스타스동",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 21. 20:57",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "스칼렛아르떼 아티스타스동 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250821-21af3b-thumb.jpg"
    },
    {
      "slug": "kw-20250821-bc590b",
      "keyword": "스칼렛아르떼 룸타입",
      "blog": "travel24bella",
      "title": "스칼렛아르떼 룸타입",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 21. 20:56",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "스칼렛아르떼 룸타입 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250821-bc590b-thumb.jpg"
    },
    {
      "slug": "kw-20250821-0f33d2",
      "keyword": "스칼렛아르떼 어덜트",
      "blog": "travel24bella",
      "title": "스칼렛아르떼 어덜트",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 21. 20:56",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "스칼렛아르떼 어덜트 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250821-0f33d2-thumb.jpg"
    },
    {
      "slug": "kw-20250821-6de57e",
      "keyword": "칸쿤 신혼여행3",
      "blog": "travel24bella",
      "title": "칸쿤 신혼여행3",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 21. 18:31",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "칸쿤 신혼여행3 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250821-6de57e-thumb.jpg"
    },
    {
      "slug": "kw-20250820-3f7c52",
      "keyword": "칸쿤 리조트 비교 2",
      "blog": "travel24bella",
      "title": "칸쿤 리조트 비교 2",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 20. 02:22",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "칸쿤 리조트 비교 2 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250820-3f7c52-thumb.jpg"
    },
    {
      "slug": "buchon-dangil-otsusun",
      "keyword": "부천 당일 옷수선",
      "blog": "leenk0310",
      "title": "부천 옷수선 바지단줄이기 착한가격 빠르고 친절한 토리네 수선집",
      "postUrl": "https://blog.naver.com/leenk0310/223775214277",
      "postDate": "2025.02.26",
      "captured": "2025. 08. 20. 02:11",
      "pages": [
        1,
        2
      ],
      "note": "",
      "thumb": "assets/captures/buchon-dangil-otsusun-thumb.jpg"
    },
    {
      "slug": "buchon-baji-susun",
      "keyword": "부천 바지수선",
      "blog": "leenk0310",
      "title": "부천 옷수선 바지단줄이기 착한가격 빠르고 친절한 토리네 수선집",
      "postUrl": "https://blog.naver.com/leenk0310/223775214277",
      "postDate": "2025.02.26",
      "captured": "2025. 08. 20. 02:11",
      "pages": [
        1,
        2
      ],
      "note": "",
      "thumb": "assets/captures/buchon-baji-susun-thumb.jpg"
    },
    {
      "slug": "kw-20250820-03671d",
      "keyword": "토리네 수선집",
      "blog": "leenk0310",
      "title": "토리네 수선집",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 20. 02:11",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "토리네 수선집 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250820-03671d-thumb.jpg"
    },
    {
      "slug": "kw-20250820-de0ea7",
      "keyword": "부천역 옷수선",
      "blog": "leenk0310",
      "title": "부천역 옷수선",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 20. 02:10",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "부천역 옷수선 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250820-de0ea7-thumb.jpg"
    },
    {
      "slug": "thehyundai-jeongjang",
      "keyword": "더현대 정장",
      "blog": "leenk0310",
      "title": "슈트패브릭 더현대 남자예복 대여 맞춤정장 원단 이지웰페이 후기",
      "postUrl": "https://blog.naver.com/leenk0310/223967131981",
      "postDate": "2025.08.11",
      "captured": "2025. 08. 20. 02:08",
      "pages": [
        1,
        2
      ],
      "note": "",
      "thumb": "assets/captures/thehyundai-jeongjang-thumb.jpg"
    },
    {
      "slug": "jeongjang-wondan",
      "keyword": "남자 정장 원단",
      "blog": "leenk0310",
      "title": "슈트패브릭 더현대 남자예복 대여 맞춤정장 원단 이지웰페이 후기",
      "postUrl": "https://blog.naver.com/leenk0310/223967131981",
      "postDate": "2025.08.11",
      "captured": "2025. 08. 20. 02:07",
      "pages": [
        1,
        2
      ],
      "note": "",
      "thumb": "assets/captures/jeongjang-wondan-thumb.jpg"
    },
    {
      "slug": "thehyundai-yebok",
      "keyword": "더현대 예복",
      "blog": "leenk0310",
      "title": "슈트패브릭 더현대 남자예복 대여 맞춤정장 원단 이지웰페이 후기",
      "postUrl": "https://blog.naver.com/leenk0310/223967131981",
      "postDate": "2025.08.11",
      "captured": "2025. 08. 20. 02:07",
      "pages": [
        1,
        2
      ],
      "note": "",
      "thumb": "assets/captures/thehyundai-yebok-thumb.jpg"
    },
    {
      "slug": "ezwelpay",
      "keyword": "이지웰페이",
      "blog": "leenk0310",
      "title": "슈트패브릭 더현대 남자예복 대여 맞춤정장 원단 이지웰페이 후기",
      "postUrl": "https://blog.naver.com/leenk0310/223967131981",
      "postDate": "2025.08.11",
      "captured": "2025. 08. 20. 02:06",
      "pages": [
        1,
        2
      ],
      "note": "",
      "thumb": "assets/captures/ezwelpay-thumb.jpg"
    },
    {
      "slug": "kw-20250819-d7d7e3",
      "keyword": "칸쿤 신혼여행",
      "blog": "travel24bella",
      "title": "칸쿤 신혼여행",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 19. 21:03",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "칸쿤 신혼여행 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250819-d7d7e3-thumb.jpg"
    },
    {
      "slug": "kw-20250819-349625",
      "keyword": "칸쿤 바다색",
      "blog": "travel24bella",
      "title": "칸쿤 바다색",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 19. 21:02",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "칸쿤 바다색 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250819-349625-thumb.jpg"
    },
    {
      "slug": "kw-20250819-603ece",
      "keyword": "칸쿤 리조트 비교",
      "blog": "travel24bella",
      "title": "칸쿤 리조트 비교",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 19. 21:00",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "칸쿤 리조트 비교 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250819-603ece-thumb.jpg",
      "views": [
        {
          "slug": "kw-20250819-603ece",
          "pages": [
            1
          ],
          "captured": "2025. 08. 19. 21:00",
          "source": "칸쿤 리조트 비교 _ 네이버 검색.pdf",
          "label": "PC"
        },
        {
          "label": "모바일",
          "slug": "kw-20250819-603ece-m",
          "pages": [
            1
          ],
          "captured": "2025. 08. 20. 02:21",
          "source": "칸쿤 리조트 비교 _ 네이버 블로그검색.pdf"
        }
      ]
    },
    {
      "slug": "kw-20250819-903518",
      "keyword": "칸쿤 여행사",
      "blog": "travel24bella",
      "title": "칸쿤 여행사",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 19. 20:54",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "칸쿤 여행사 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250819-903518-thumb.jpg"
    },
    {
      "slug": "kw-20250819-e173db",
      "keyword": "칸쿤 호텔 여행사",
      "blog": "travel24bella",
      "title": "칸쿤 호텔 여행사",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 19. 20:54",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "칸쿤 호텔 여행사 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250819-e173db-thumb.jpg",
      "views": [
        {
          "slug": "kw-20250819-e173db",
          "pages": [
            1
          ],
          "captured": "2025. 08. 19. 20:54",
          "source": "칸쿤 호텔 여행사 _ 네이버 검색.pdf",
          "label": "PC"
        },
        {
          "label": "모바일",
          "slug": "kw-20250819-e173db-m",
          "pages": [
            1
          ],
          "captured": "2025. 08. 20. 02:23",
          "source": "칸쿤 호텔 여행사 _ 네이버 블로그 검색.pdf"
        }
      ]
    },
    {
      "slug": "kw-20250819-c303ca",
      "keyword": "칸쿤 신혼여행 여행사",
      "blog": "travel24bella",
      "title": "칸쿤 신혼여행 여행사",
      "postUrl": "",
      "postDate": "",
      "captured": "2025. 08. 19. 20:53",
      "pages": [
        1
      ],
      "note": "글 링크 확인 필요",
      "source": "칸쿤 신혼여행 여행사 _ 네이버 검색.pdf",
      "thumb": "assets/captures/kw-20250819-c303ca-thumb.jpg"
    }
  ]
};
