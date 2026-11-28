/**
 * 카카오엔터프라이즈 AI 공통과정 사전 설문 폼 생성 스크립트
 * 참고 폼: 'AI 활용 현황 및 교육 니즈 설문' (직군·직렬 분기, SECTION 1~5 구조)
 *
 * 사용법: script.google.com 에서 새 프로젝트를 만들고 이 코드를 붙여 넣은 뒤
 * createSurvey 함수를 실행하세요. 실행 로그(Logger)에 편집 링크, 응답 링크,
 * 그리고 직군별 응답 경로 점검 결과가 나옵니다.
 * 처음 실행할 때 Forms 권한 승인 화면이 나옵니다.
 *
 * 구조
 *  SECTION 1 직군과 직렬 (+ 참여 차수)
 *    Staff → Staff 직렬 / Business → Business 직렬 / 기타 → 직접 입력 / PM·PjM·Design → 바로 SECTION 2
 *  SECTION 2 개인 AI/AX 이용 현황 (참고 폼 Q2·Q3과 동일)
 *  SECTION 3 현재 소속 팀의 AI/AX 현황 (참고 폼 Q4·Q5와 동일, SECTION 2와 같은 페이지)
 *  SECTION 4 업무 활용 경험과 교육 수요 (참고 폼 Q6~Q11과 동일)
 *  SECTION 5 이번 공통과정에 바라는 점 (공통과정 전용 Q12~Q15)
 *
 * Q1~Q11은 참고 폼과 번호·문구·보기를 그대로 맞췄습니다. 두 설문 결과를 같은 기준으로 비교할 수 있습니다.
 */
function createSurvey() {
  var form = FormApp.create('AI 공통과정 사전 설문');
  form.setDescription(
    '12월 AI 공통과정(3시간)을 크루 여러분의 업무에 맞춰 준비하고 있습니다. 과정 전에 지금 AI를 어떻게 활용하고 계신지, 어디가 막히는지 먼저 여쭙니다. 응답 내용은 실습 예제와 사례 선정에 반영하겠습니다. 감사합니다.\n\n' +
    '- 소요 시간: 약 5~7분 (서술 작성에 따라 다름)\n' +
    '- 직군에 따라 직렬 선택 문항이 표시됩니다.\n' +
    '- 이름·이메일은 수집하지 않습니다. 응답 결과는 직군·차수 단위로만 요약해 교육 기획에 활용합니다.\n' +
    '- 서술 응답에는 고객사명, 개인정보, 사내 기밀 수치를 적지 말아 주세요.');
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);
  form.setProgressBar(true);
  form.setConfirmationMessage('응답해 주셔서 감사합니다. 과정 준비에 반영하겠습니다. 당일 뵙겠습니다!');

  function atMost(n) {
    return FormApp.createCheckboxValidation()
      .setHelpText('최대 ' + n + '개까지 선택할 수 있습니다.').requireSelectAtMost(n).build();
  }
  function mc(title, choices, req, other, help) {
    var it = form.addMultipleChoiceItem().setTitle(title).setRequired(!!req);
    if (help) it.setHelpText(help);
    it.setChoiceValues(choices);
    if (other) it.showOtherOption(true);
    return it;
  }
  // max: 최대 선택 개수 (기본 3)
  function cb(title, choices, req, other, help, max) {
    var it = form.addCheckboxItem().setTitle(title).setRequired(!!req);
    if (help) it.setHelpText(help);
    it.setChoiceValues(choices);
    if (other) it.showOtherOption(true);
    it.setValidation(atMost(max || 3));
    return it;
  }
  function para(title, help, req) {
    var it = form.addParagraphTextItem().setTitle(title).setRequired(!!req);
    if (help) it.setHelpText(help);
    return it;
  }
  function shortT(title, help, req) {
    var it = form.addTextItem().setTitle(title).setRequired(!!req);
    if (help) it.setHelpText(help);
    return it;
  }

  // ---------- SECTION 1 · 직군과 직렬 (1페이지) ----------
  form.addSectionHeaderItem().setTitle('SECTION 1 · 직군과 직렬')
    .setHelpText('마이카카오 > 나의인사정보 > 직군/직렬에서 확인해 주세요. Product Manager·Project Manager·Design은 직군과 직렬이 같으므로 추가 직렬 질문을 생략합니다.');
  mc('Q0. 참여 예정인 공통과정 차수를 골라 주세요.',
     ['12월 10일', '12월 15일', '아직 정하지 않음'], true, false);
  var job = form.addMultipleChoiceItem().setTitle('Q1. 본인의 직군을 선택해 주세요.').setRequired(true);

  // ---------- 직렬 페이지 ----------
  var staffPage = form.addPageBreakItem().setTitle('Staff 직렬');
  mc('Q1-1. 본인의 직렬을 선택해 주세요.', ['HR', 'Finance/Accounting', 'GA', 'GR', 'Legal'], true, false);

  var bizPage = form.addPageBreakItem().setTitle('Business 직렬');
  mc('Q1-1. 본인의 직렬을 선택해 주세요.', ['Sales', 'Business Development'], true, false);

  var etcPage = form.addPageBreakItem().setTitle('기타 직군·직렬');
  shortT('Q1-1. 본인의 직군과 직렬을 적어 주세요.', '예: 직군 / 직렬', false);

  // ---------- SECTION 2 · 개인 AI/AX 이용 현황 ----------
  var sec2 = form.addPageBreakItem().setTitle('SECTION 2 · 개인 AI/AX 이용 현황');
  mc('Q2. 현재 본인의 AI 활용 수준은 어느 단계에 가장 가깝다고 생각하시나요?', [
    '관심 단계 — AI 도구를 거의 사용해 보지 않았거나 관심만 있는 상태',
    '탐색 단계 — 필요할 때 가끔 질문·검색 용도로 사용해 봄',
    '활용 단계 — 문서 작성·요약 등 일부 업무에 정기적으로 활용',
    '내재화 단계 — 주요 업무 흐름 곳곳에 AI를 일상적으로 결합해 활용',
    '혁신 단계 — AI로 업무 방식을 재설계하거나 자동화·에이전트를 직접 구성'], true, false);
  cb('Q3. AI 활용 확산의 가장 큰 장애요인은 무엇이라고 생각하시나요?', [
    'AI를 어떻게 활용해야 할지 방법·노하우를 잘 모름',
    '내 업무에 적용할 구체적인 사례를 찾기 어려움',
    '결과물의 정확도·신뢰성이 걱정됨 (환각 등)',
    '보안·개인정보·사내 정보 유출이 우려됨',
    '쓸 수 있는 도구·유료 라이선스가 부족함',
    '배우고 시도해 볼 시간이 부족함',
    '프롬프트 작성 등 사용 자체가 어렵게 느껴짐',
    '사내 시스템·데이터와 연결해 쓰기 어려움',
    '사용 가능 범위 등 가이드라인이 불명확함',
    '아직 필요성을 크게 느끼지 못함',
    '현재 큰 어려움 없음',
    '판단하기 어려움'], true, true,
    "최대 3개까지 선택해 주세요. 해당되는 항목이 없으면 '현재 큰 어려움 없음'을 선택해 주세요.");

  // ---------- SECTION 3 · 현재 소속 팀의 AI/AX 현황 (같은 페이지, 제목만) ----------
  form.addSectionHeaderItem().setTitle('SECTION 3 · 현재 소속 팀의 AI/AX 현황')
    .setHelpText('다음 질문은 현재 소속 팀을 기준으로 답해 주세요.');
  mc('Q4. 현재 소속 팀의 AI 활용 수준은 어느 단계에 가장 가깝다고 생각하시나요?', [
    '미도입 — 팀 차원의 AI 활용이 거의 없음',
    '개인 실험 — 일부 구성원이 개인적으로 시도하는 수준',
    '부분 적용 — 팀 내 일부 업무에 AI를 활용',
    '확산 — 팀 전반의 업무 프로세스에 AI가 표준처럼 적용됨',
    'AI Native — AI를 전제로 업무와 팀 운영이 재설계됨',
    '잘 모르겠음 — 현재 소속 팀의 AI 활용 수준을 판단하기 어려움'], true, false);
  cb('Q5. 현재 소속 팀에서 AI 활용을 확대하는 데 가장 큰 장애요인은 무엇인가요?', [
    '리더·조직 차원의 AX 방향성과 우선순위가 불명확함',
    '조직 내 활용 사례·성공 경험 공유가 부족함',
    '구성원 간 AI 활용 역량 편차가 큼',
    '보안·컴플라이언스 정책상 제약이 큼',
    '전사 표준 AI 도구·인프라가 부족함',
    '기존 업무 프로세스·시스템이 AI 적용에 맞지 않음',
    '활용할 데이터가 흩어져 있거나 정리되어 있지 않음',
    'AI 활용 성과에 대한 평가·인정 체계가 없음',
    '교육·학습 기회가 부족함',
    '변화에 대한 부담감·심리적 저항',
    '현재 큰 어려움 없음',
    '판단하기 어려움'], true, true,
    "최대 3개까지 선택해 주세요. 해당되는 항목이 없으면 '현재 큰 어려움 없음'을 선택해 주세요.");

  // ---------- SECTION 4 · 업무 활용 경험과 교육 수요 ----------
  form.addPageBreakItem().setTitle('SECTION 4 · 업무 활용 경험과 교육 수요');
  para('Q6. AI를 활용해 해결하거나 개선하고 싶은 업무가 있다면, 어떤 업무에 어떻게 활용하고 싶은지 적어주세요. 만들고 싶은 결과물이나 기능이 있다면 함께 적어주세요. (선택 응답)',
    '💡 작성 안내\n아래 양식을 참고해 현재 생각하고 계신 내용을 자유롭게 작성해 주세요. 아직 아이디어 단계여도 괜찮으며, 구체적인 AI 도구나 구현 방법을 모르셔도 됩니다.\n\n① 대상 업무와 현재의 어려움:\n② AI 활용 구상:\n③ 기대 산출물과 개선 효과:\n\n※ 위 양식을 복사해 사용하셔도 됩니다. 작성 가능한 항목만 적어주세요.', false);
  mc('Q7. 현재 업무에서 AI 도구를 얼마나 활용하고 계신가요? (예: ChatGPT, Claude 등)',
     ['거의 사용하지 않음', '월 몇 회, 필요할 때만', '주 1~2회', '주 3~4회', '매일 업무에 활용'], true, false);
  cb('Q8. 현재 업무에서 AI를 활용하고 있는 주요 업무는 무엇인가요?', [
    '문서·보고서 초안 작성', '메일·메시지·공지문 작성', '회의록 정리·요약', '자료 조사·리서치·트렌드 분석',
    '데이터 분석·엑셀 수식·시각화', '기획 아이디어 발굴 (브레인스토밍)', '번역·외국어 커뮤니케이션', '발표자료(PPT) 구성·작성',
    '계약서·규정 등 문서 검토', '반복 업무 자동화 (스크립트·워크플로)', '아직 AI를 활용하는 업무가 없음'], true, true,
    "최대 3개까지 선택해 주세요. 해당되는 항목이 없으면 '아직 AI를 활용하는 업무가 없음'을 선택해 주세요.");
  cb('Q9. 최근 4주 동안 실제 업무에 주로 사용한 AI 도구는 무엇인가요?', [
    'ChatGPT', 'Claude', 'Gemini', 'Microsoft Copilot', 'Perplexity', 'NotebookLM', 'Notion AI',
    'Claude Code·Cursor 등 에이전트형 도구', 'Gamma 등 문서·슬라이드 생성 도구', '이미지·영상 생성 도구 (Midjourney 등)',
    '사내 AI 도구·서비스', '최근 4주 동안 사용한 도구 없음'], true, true,
    "최대 3개까지 선택해 주세요. 해당되는 항목이 없으면 '최근 4주 동안 사용한 도구 없음'을 선택해 주세요.");
  var bottleneck = [
    '보고서·기획서 등 문서 작성', '회의 준비, 회의록 정리·후속 공유', '데이터 취합·정리·집계 (엑셀 등)', '정기 현황·리포트 자료 작성',
    '자료 조사, 시장·경쟁사 분석', '메일·메신저 문의 응대', '결재·품의·정산 등 행정 처리', '계약서·규정·정책 문서 검토',
    '발표자료(PPT) 제작', '여러 시스템 간 데이터 입력·이관', '일정·리소스 조율'];
  cb('Q10. 현재 업무에서 가장 병목이 크거나 반복적으로 많은 시간이 소요되는 업무는 무엇인가요?', bottleneck, true, true, '최대 3개 선택해 주세요.');
  cb('Q11. 위 업무 중 AI 적용 효과가 가장 클 것으로 생각되는 영역은 무엇인가요?', bottleneck.concat(['아직 정하기 어려움']), true, true,
    "최대 3개까지 선택해 주세요. 해당되는 항목이 없으면 '아직 정하기 어려움'을 선택해 주세요.");

  // ---------- SECTION 5 · 이번 공통과정에 바라는 점 (공통과정 전용) ----------
  form.addPageBreakItem().setTitle('SECTION 5 · 이번 공통과정에 바라는 점')
    .setHelpText('12월 3시간 공통과정의 실습 구성에 바로 반영하는 질문입니다.');
  cb('Q12. 이번 3시간 과정에서 가장 얻고 싶은 것은 무엇인가요?', [
    '내 업무에 바로 쓸 수 있는 활용법',
    '프롬프트를 잘 쓰는 방법',
    'AI 결과물의 정확성 검증과 근거 확인 방법',
    'AI 활용 시 보안·저작권 가이드',
    '반복 업무 자동화 방법 (워크플로·에이전트)',
    '나만의 AI 비서 만들기 (GPTs·Claude Projects 등)',
    '다른 직군의 활용 사례'], true, true, '최대 2개 선택해 주세요.', 2);
  mc('Q13. 실습은 어떤 방식이 가장 도움이 될까요?', [
    '강사 시연을 보며 단계별로 따라 하기',
    '준비된 예제로 직접 실습',
    '내 실제 업무 자료로 실습 (민감정보 제외)',
    '동료와 짝·조별로 과제 해결'], true, false, '하나만 선택해 주세요.');
  shortT('Q14. 실습에서 직접 다뤄 보고 싶은 내 업무 하나를 적어 주세요. (선택 응답)',
    '예: 주간 현황 보고 취합, 고객 문의 1차 답변 초안, 회의록 정리', false);
  para('Q15. 과정 전에 궁금한 점이나 강사에게 미리 묻고 싶은 것이 있다면 적어 주세요. (선택 응답)', '', false);

  // ---------- 분기 설정 ----------
  // 직군: Staff·Business·기타는 직렬 페이지로, 나머지는 바로 SECTION 2로
  job.setChoices([
    job.createChoice('Product Manager', sec2),
    job.createChoice('Project Manager', sec2),
    job.createChoice('Design', sec2),
    job.createChoice('Business', bizPage),
    job.createChoice('Staff', staffPage),
    job.createChoice('기타', etcPage)
  ]);
  // 주의: PageBreakItem.setGoToPage 는 "이 구분선 바로 앞 페이지"를 마친 뒤의 이동을 정합니다.
  // 참고 폼도 같은 방식으로 저장되어 있습니다 (Business 직렬·기타 구분선에 SECTION 2 이동이 걸림).
  bizPage.setGoToPage(sec2);  // Staff 직렬 페이지 끝 → SECTION 2
  etcPage.setGoToPage(sec2);  // Business 직렬 페이지 끝 → SECTION 2
  // 기타 페이지는 바로 다음이 SECTION 2라 설정 불필요

  Logger.log('편집 링크: ' + form.getEditUrl());
  Logger.log('응답 링크: ' + form.getPublishedUrl());
  Logger.log('--- 분기 점검 (모든 경로가 OK여야 함) ---');
  verifyNavigation(form.getId());
  return form.getEditUrl();
}

/**
 * 분기 점검. 직군별로 폼을 실제 응답 순서대로 따라가 보고
 * 지나가는 페이지 목록과 기대값을 비교해 로그로 남깁니다. createSurvey 끝에서 자동 실행.
 * 이미 만든 폼을 다시 점검할 때는 checkByUrl 에 편집 링크를 넣어 실행하세요.
 */
function verifyNavigation(formId) {
  var form = FormApp.openById(formId);
  var pages = splitPages(form);
  var jobs = {
    'Product Manager': null,
    'Project Manager': null,
    'Design': null,
    'Business': 'Business 직렬',
    'Staff': 'Staff 직렬',
    '기타': '기타 직군·직렬'
  };
  var allOk = true;
  Object.keys(jobs).forEach(function (j) {
    var path = walk(pages, [j]);
    var expected = ['(시작)'];
    if (jobs[j]) expected.push(jobs[j]);
    expected.push('SECTION 2 · 개인 AI/AX 이용 현황', 'SECTION 4 · 업무 활용 경험과 교육 수요',
                  'SECTION 5 · 이번 공통과정에 바라는 점', '(제출)');
    var ok = path.join(' > ') === expected.join(' > ');
    if (!ok) allOk = false;
    Logger.log((ok ? 'OK  ' : 'NG  ') + j + ' : ' + path.join(' > '));
    if (!ok) Logger.log('    기대값: ' + expected.join(' > '));
  });
  Logger.log(allOk ? '=> 모든 경로 정상' : '=> NG 경로가 있습니다. 분기 설정을 확인하세요.');
  return allOk;
}

/** 편집 링크로 이미 만든 폼을 다시 점검할 때 사용 */
function checkByUrl() {
  var url = '여기에_편집_링크';
  verifyNavigation(FormApp.openByUrl(url).getId());
}

// 폼 항목을 페이지 단위로 나눕니다. pages[i].br 은 그 페이지를 여는 구분선(첫 페이지는 null)
function splitPages(form) {
  var pages = [{ br: null, title: '(시작)', items: [] }];
  form.getItems().forEach(function (it) {
    if (it.getType() === FormApp.ItemType.PAGE_BREAK) {
      var pb = it.asPageBreakItem();
      pages.push({ br: pb, title: pb.getTitle(), items: [] });
    } else {
      pages[pages.length - 1].items.push(it);
    }
  });
  return pages;
}

// answers 에 들어 있는 선택지 값을 고른다고 가정하고 페이지 이동 경로를 따라갑니다.
function walk(pages, answers) {
  function indexOfBreak(pb) {
    for (var k = 1; k < pages.length; k++) if (pages[k].br.getId() === pb.getId()) return k;
    return -1;
  }
  function jump(goto, nav) {
    if (goto) return indexOfBreak(goto);
    if (nav === FormApp.PageNavigationType.SUBMIT) return pages.length;
    if (nav === FormApp.PageNavigationType.RESTART) return 0;
    if (nav === FormApp.PageNavigationType.GO_TO_PAGE) return -1;
    return null; // CONTINUE
  }
  var path = [], i = 0, guard = 0;
  while (i < pages.length && guard++ < 50) {
    path.push(pages[i].title);
    var next = null;
    // 1) 선택지 기반 이동 (답한 선택지에 이동이 걸려 있으면 우선)
    pages[i].items.forEach(function (it) {
      if (it.getType() !== FormApp.ItemType.MULTIPLE_CHOICE) return;
      it.asMultipleChoiceItem().getChoices().forEach(function (c) {
        if (answers.indexOf(c.getValue()) < 0) return;
        var n = jump(c.getGotoPage(), c.getPageNavigationType());
        if (n !== null) next = n;
      });
    });
    // 2) 다음 구분선에 걸린 페이지 이동 (= 이 페이지를 마친 뒤의 이동)
    if (next === null && i + 1 < pages.length) {
      var nb = pages[i + 1].br;
      next = jump(nb.getGoToPage(), nb.getPageNavigationType());
    }
    if (next === null) next = i + 1;
    if (next < 0) { path.push('(이동 대상 오류)'); break; }
    i = next;
  }
  path.push(i >= pages.length ? '(제출)' : '(반복 감지)');
  return path;
}
