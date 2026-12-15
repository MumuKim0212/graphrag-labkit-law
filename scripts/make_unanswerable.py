"""The self-written unanswerable set (report/PLAN.md section 2): questions the 63 laws of the scope do not answer,
written from the corpus and general legal knowledge, without any system result. Three kinds, near misses on purpose:
- `out_of_scope_law`: governed by a law outside the scope, often next to one inside it (주택임대차 vs 상가건물 임대차);
- `deleted_article`: the article that held the answer is deleted (`제241조 삭제 <2016.1.6>`), so the corpus says only
  that it is gone;
- `missing_fact`: the law is in scope but leaves the asked fact to a decree, rule, table or court that is not.

    python -I scripts/make_unanswerable.py corpus/pages.jsonl golden/unanswerable.jsonl --seed 20261215 [--probe]

`--probe` writes nothing: for each question it prints the pages that contain all of one of its probe term groups, so
a person can confirm that none of them answers it (golden/review_log.md records that check). Without it, the file is
written with a split stratified by kind (half dev, rounded up, with the same seed as golden.jsonl); refused if it
exists. Items: `set: unanswerable`, `answerable: false`, `expected_behavior: abstain`, no targets or evidence,
`target_answer` saying why the documents do not answer, `kind`, `source: self`.
"""

import argparse
import collections
import json
import random
import sys
import unicodedata
from pathlib import Path

# (qid, kind, question, why the documents do not answer, probe term groups)
ITEMS = [
    # ---- out_of_scope_law
    ("U001", "out_of_scope_law",
     "갑은 서울의 아파트를 보증금 3억 원, 기간 2년으로 임차하여 가족과 함께 살고 있다. 계약 만료 6개월 전 갑은 임대인 을에게 "
     "계약 갱신을 요구하려 한다.\n\n주거용 주택의 임차인은 계약갱신요구권을 몇 번 행사할 수 있으며, 갱신될 때 차임과 보증금의 증액은 "
     "얼마까지 할 수 있는가?",
     "주거용 주택 임대차의 계약갱신요구권과 증액 한도는 주택임대차보호법에 있으며 이 법은 문서에 없다. 문서의 상가건물 임대차보호법은 "
     "상가건물에만 적용되므로 답할 수 없다.",
     [["주택", "갱신"], ["주거용", "임대차"]]),
    ("U002", "out_of_scope_law",
     "갑은 편의점에서 시간제로 일하는데, 사장 을은 시간당 9천 원을 지급하고 있다.\n\n올해 적용되는 최저임금 시간급은 얼마이며, "
     "최저임금보다 적게 지급한 사용자는 어떤 처벌을 받는가?",
     "최저임금액과 미달 지급의 벌칙은 최저임금법과 고용노동부 고시에 있으며 문서에 없다. 근로기준법에는 최저임금액이 없다.",
     [["최저임금"]]),
    ("U003", "out_of_scope_law",
     "온라인 쇼핑몰을 운영하는 갑 회사가 회원 가입 과정에서 고객의 동의 없이 주민등록번호를 수집하여 보관해 왔다.\n\n이 경우 갑 회사에 "
     "부과될 수 있는 과징금의 상한은 얼마인가?",
     "주민등록번호의 무단 수집과 과징금은 개인정보 보호법에 있으며 문서에 없다.",
     [["주민등록번호", "과징금"], ["개인정보", "과징금"]]),
    ("U004", "out_of_scope_law",
     "소설가 갑은 2000년에 사망했고, 출판사 을은 갑의 장편소설을 유족의 허락 없이 다시 출간하려 한다.\n\n갑의 소설에 대한 "
     "저작재산권은 언제까지 보호되는가?",
     "저작재산권의 보호기간은 저작권법에 있으며 문서에 없다.",
     [["저작재산권"], ["저작권", "보호기간"]]),
    ("U005", "out_of_scope_law",
     "갑은 비상장 주식회사의 대표이사로 선임되었다. 정관에는 이사의 임기에 관한 정함이 없다.\n\n주식회사 이사의 임기는 법률상 최장 "
     "몇 년인가?",
     "주식회사 이사의 임기는 상법에 있으며 상법은 문서의 범위에 없다.",
     [["이사의 임기", "3년"], ["주식회사", "이사", "임기"]]),
    ("U006", "out_of_scope_law",
     "갑은 회식 후 승용차를 운전하다 단속에 걸렸고 혈중알코올농도는 0.05퍼센트로 측정되었다. 갑은 처음 적발되었다.\n\n이 경우 갑에게 "
     "적용되는 형사처벌의 범위는 어떻게 되는가?",
     "음주운전의 기준과 형사처벌은 도로교통법(제44조, 제148조의2)에 있다. 문서에는 도로교통법 시행령만 있고 법률 본문의 벌칙은 없다.",
     [["혈중알코올농도"], ["술에 취한 상태", "징역"]]),
    ("U007", "out_of_scope_law",
     "중학생 갑(15세)이 같은 반 친구의 휴대전화를 훔쳐 가정법원 소년부에 송치되었다.\n\n가정법원이 갑에게 내릴 수 있는 "
     "보호처분에는 어떤 종류가 있는가?",
     "소년보호사건의 보호처분은 소년법에 있으며 문서에 없다.",
     [["보호처분", "소년"], ["소년부"]]),
    ("U008", "out_of_scope_law",
     "상시 근로자 80명을 고용한 제조업체를 운영하는 갑은 사업장의 안전관리 체계를 갖추려 한다.\n\n이 사업장은 안전관리자를 몇 명 "
     "선임해야 하는가?",
     "안전관리자의 선임 기준은 산업안전보건법과 그 시행령에 있으며 문서에 없다.",
     [["안전관리자"]]),
    ("U009", "out_of_scope_law",
     "갑은 자동차 의무보험(책임보험) 계약이 끝난 뒤 20일 동안 보험에 다시 가입하지 않은 채 차량을 운행했다.\n\n의무보험에 "
     "가입하지 않은 자동차 보유자에게 부과되는 과태료는 얼마인가?",
     "자동차 의무보험과 미가입 과태료는 자동차손해배상 보장법에 있으며 문서에 없다.",
     [["의무보험"], ["책임보험", "과태료"]]),
    ("U010", "out_of_scope_law",
     "직장인 갑은 소득이 없는 어머니 을을 부양하고 있다.\n\n을이 갑의 건강보험 피부양자로 인정받으려면 어떤 소득과 재산 요건을 "
     "충족해야 하는가?",
     "건강보험 피부양자 요건은 국민건강보험법과 그 시행규칙에 있으며 문서에 없다.",
     [["피부양자", "건강보험"]]),
    ("U011", "out_of_scope_law",
     "갑은 을로부터 단독주택을 매수하는 계약을 체결하고 잔금을 모두 지급하였다.\n\n갑은 잔금 지급일부터 언제까지 소유권이전등기를 "
     "신청해야 하며, 기간을 넘기면 어떤 제재를 받는가?",
     "부동산 소유권이전등기의 신청 기간과 제재는 부동산등기 특별조치법에 있으며 문서에 없다. 문서의 상업등기법은 상업등기만 다룬다.",
     [["소유권이전등기", "신청"], ["부동산", "등기", "기간"]]),
    ("U012", "out_of_scope_law",
     "갑은 공인중개사 을의 중개로 5억 원짜리 아파트를 매수하였다.\n\n을이 갑에게 받을 수 있는 중개보수의 상한은 얼마인가?",
     "중개보수의 한도는 공인중개사법과 그 시행규칙, 시·도 조례에 있으며 문서에 없다.",
     [["중개보수"], ["공인중개사"]]),
    ("U013", "out_of_scope_law",
     "갑은 살인 혐의로 구속기소되어 200일 동안 구금되었으나 항소심에서 무죄 판결을 받아 확정되었다.\n\n갑이 구금에 대하여 청구할 수 "
     "있는 형사보상금은 하루에 얼마를 기준으로 정해지는가?",
     "구금에 대한 형사보상금의 산정 기준은 형사 보상 및 명예회복에 관한 법률에 있으며 문서에 없다. 형사소송법의 비용보상은 재판에 든 "
     "비용에 관한 것이다.",
     [["형사보상"], ["구금", "보상금"]]),
    ("U014", "out_of_scope_law",
     "상시 근로자 50명을 고용한 회사를 운영하는 갑에게 노동조합이 없다.\n\n이 회사는 노사협의회를 설치해야 하며, 노사협의회는 몇 개월마다 "
     "정기회의를 열어야 하는가?",
     "노사협의회의 설치와 정기회의는 근로자참여 및 협력증진에 관한 법률에 있으며 문서에 없다.",
     [["노사협의회"]]),
    ("U015", "out_of_scope_law",
     "외국인 유학생 갑의 체류기간이 다음 달 끝나는데, 갑은 졸업 후 구직 활동을 위해 한국에 더 머물고자 한다.\n\n갑은 체류기간 연장 "
     "허가를 언제까지 신청해야 하며, 허가 없이 체류하면 어떤 처벌을 받는가?",
     "외국인의 체류기간 연장과 위반 시 처벌은 출입국관리법에 있으며 문서에 없다.",
     [["체류기간"], ["출입국"]]),
    ("U016", "out_of_scope_law",
     "갑은 남편 을에게 지속적으로 폭행을 당해 경찰에 신고하였다.\n\n법원이 을에게 내릴 수 있는 임시조치에는 어떤 것들이 있으며, "
     "피해자 주거로부터 몇 미터 이내 접근을 금지할 수 있는가?",
     "가정폭력 행위자에 대한 임시조치는 가정폭력범죄의 처벌 등에 관한 특례법에 있으며 문서에 없다. 성폭력범죄의 처벌 등에 관한 특례법은 "
     "가정폭력의 임시조치를 정하지 않는다.",
     [["임시조치"], ["가정폭력"]]),
    # ---- deleted_article
    ("U017", "deleted_article",
     "갑은 배우자 을이 병과 부정한 관계를 맺어 온 사실을 알게 되었다. 갑은 을과 병을 형사고소하려 한다.\n\n형법상 간통죄의 법정형은 "
     "어떻게 되는가?",
     "형법 제241조(간통)는 2016. 1. 6. 삭제되어 문서에는 삭제 표시만 있고 법정형은 없다.",
     [["간통"]]),
    ("U018", "deleted_article",
     "갑은 결혼할 생각이 없으면서도 혼인을 약속하여 을과 성관계를 가졌다.\n\n형법상 혼인빙자간음죄의 법정형과 처벌 요건은 무엇인가?",
     "형법 제304조(혼인빙자등에 의한 간음)는 2012. 12. 18. 삭제되어 문서에는 삭제 표시만 있다.",
     [["혼인을 빙자"], ["혼인빙자"]]),
    ("U019", "deleted_article",
     "갑은 분만 직후 경제적 어려움을 이유로 갓 태어난 아이를 살해하였다.\n\n형법상 영아살해죄의 법정형은 어떻게 되는가?",
     "형법 제251조(영아살해)는 2023. 8. 8. 삭제되어 문서에는 영아살해죄의 법정형이 없다.",
     [["영아"], ["분만 중 또는 분만 직후"]]),
    ("U020", "deleted_article",
     "미혼모 갑은 출산 직후 양육할 수 없다고 생각하여 아이를 병원 앞에 두고 떠났다.\n\n형법상 영아유기죄의 법정형은 얼마인가?",
     "형법 제272조(영아유기)는 2023. 8. 8. 삭제되어 문서에는 영아유기죄의 법정형이 없다.",
     [["영아"]]),
    ("U021", "deleted_article",
     "갑은 석조 건물을 지어 소유할 목적으로 을의 토지를 빌리는 임대차계약을 체결하면서 기간을 30년으로 정하였다.\n\n민법상 이러한 "
     "토지임대차의 존속기간은 최장 몇 년으로 제한되는가?",
     "민법 제651조(임대차존속기간)는 2016. 1. 6. 삭제되어 문서에는 임대차 존속기간의 상한이 없다.",
     [["존속기간", "석조"], ["임대차", "20년"]]),
    ("U022", "deleted_article",
     "호주인 갑이 사망하였고, 갑에게는 장남 을과 장녀 병이 있다.\n\n민법상 갑의 호주를 승계할 1순위 상속인은 누구인가?",
     "민법의 호주승계 규정(제980조부터 제995조, 제778조 등)은 2005. 3. 31. 삭제되어 문서에는 호주승계 순위가 없다.",
     [["호주"]]),
    ("U023", "deleted_article",
     "내국인 갑이 외국 언론과의 인터뷰에서 대한민국 정부를 모욕하고 비방하는 발언을 하였다.\n\n형법상 국가모독죄로 처벌되는 요건과 "
     "법정형은 무엇인가?",
     "형법 제104조의2(국가모독등)는 1988. 12. 31. 삭제되어 문서에는 삭제 표시만 있다.",
     [["국가모독"], ["대한민국을 모욕"]]),
    # ---- missing_fact
    ("U024", "missing_fact",
     "갑은 회사에서 3년 근무하다 퇴직하였는데, 퇴직 직전 3개월 중 1개월은 출산전후휴가 기간이었다.\n\n평균임금을 산정할 때 출산전후휴가 "
     "기간과 그 기간에 받은 임금은 산정 기간에서 빼는가?",
     "근로기준법 제2조는 평균임금을 정의하고, 산정 기간에서 빼는 기간은 근로기준법 시행령 제2조에 있다. 시행령은 문서에 없어 답할 수 없다.",
     [["평균임금", "출산전후휴가"], ["평균임금", "산정기간", "제외"]]),
    ("U025", "missing_fact",
     "근로자 갑은 무주택자로서 본인 명의로 주택을 구입하려고 회사에 퇴직금 중간정산을 신청하였다.\n\n주택 구입 외에 퇴직금 중간정산을 "
     "받을 수 있는 사유에는 구체적으로 어떤 것들이 있는가?",
     "근로자퇴직급여 보장법 제8조 제2항은 중간정산 사유를 대통령령에 맡기고, 사유의 목록은 같은 법 시행령 제3조에 있다. 시행령은 문서에 없다.",
     [["중간정산"]]),
    ("U026", "missing_fact",
     "갑은 을에게 빌린 돈을 갚지 못해 을이 갑의 집에 있는 유체동산에 강제집행을 신청하였다. 갑의 집에는 생활비로 쓰려고 둔 현금이 "
     "있다.\n\n채무자의 1개월 생계비로서 압류할 수 없는 현금은 구체적으로 얼마까지인가?",
     "민사집행법 제195조 제3호는 압류금지 생계비를 대통령령이 정하는 액수에 맡기며, 그 금액은 시행령에 있어 문서에 없다.",
     [["생계비", "압류"]]),
    ("U027", "missing_fact",
     "갑은 서울에서 보증금 5억 원, 월세 300만 원에 상가를 임차하여 음식점을 운영하고 있다.\n\n상가건물 임대차보호법이 갑의 임대차에 "
     "전부 적용되는지 판단할 때 기준이 되는 서울의 보증금액(환산보증금) 한도는 얼마인가?",
     "상가건물 임대차보호법 제2조는 적용 범위를 대통령령으로 정하는 보증금액에 맡기고, 지역별 금액은 같은 법 시행령에 있다. 시행령은 "
     "문서에 없다.",
     [["보증금액", "대통령령"], ["환산"]]),
    ("U028", "missing_fact",
     "갑과 을은 20년간 혼인 생활을 하다 이혼하기로 하였고, 혼인 중 마련한 아파트를 두고 다투고 있다.\n\n혼인 기간이 20년인 부부의 "
     "재산분할에서 법원은 보통 몇 퍼센트의 분할 비율을 인정하는가?",
     "민법 제839조의2는 법원이 쌍방의 협력으로 이룬 재산의 액수와 그 밖의 사정을 참작해 분할의 액수와 방법을 정한다고만 하고, 분할 "
     "비율은 정하지 않는다.",
     [["재산분할"], ["분할", "비율"]]),
    ("U029", "missing_fact",
     "갑은 사기 혐의로 구속되어 보석을 청구하려 한다.\n\n법원이 정하는 보석보증금은 피해액의 몇 퍼센트 또는 얼마를 기준으로 "
     "산정되는가?",
     "형사소송법 제99조는 보석 조건을 정할 때 고려할 사항만 나열하고, 보석보증금의 구체적 금액이나 비율은 정하지 않는다.",
     [["보증금", "보석"], ["보석", "피해"]]),
    ("U030", "missing_fact",
     "갑은 을을 상대로 1억 원의 대여금 반환 청구 소송을 제1심 법원에 제기하려 한다.\n\n소장에 붙여야 하는 인지액은 얼마인가?",
     "소장에 붙이는 인지액은 민사소송 등 인지법에 있으며 문서에 없다. 민사소송법은 인지를 붙이도록 할 뿐 금액은 정하지 않는다.",
     [["인지", "소장"], ["인지액"]]),
    ("U031", "missing_fact",
     "승용차를 운전하던 갑이 교차로에서 신호를 위반하다 경찰에 적발되었다.\n\n갑에게 부과되는 범칙금은 얼마이며, 부과되는 벌점은 "
     "몇 점인가?",
     "신호위반의 범칙금액은 도로교통법 시행령의 별표에 있고 벌점은 도로교통법 시행규칙 별표에 있는데, 문서에는 별표의 표가 없고 "
     "시행규칙도 없다.",
     [["범칙금", "신호"], ["벌점"]]),
    ("U032", "missing_fact",
     "갑은 헌법소원 심판을 청구하려 하지만 변호사를 선임할 자력이 없어 국선대리인 선임을 신청하였다.\n\n헌법재판소가 선정한 "
     "국선대리인에게 지급되는 보수는 얼마인가?",
     "헌법재판소법 제70조는 국선대리인 보수를 헌법재판소규칙으로 정한다고 하며, 금액은 문서에 없다.",
     [["국선대리인", "보수"]]),
    ("U033", "missing_fact",
     "갑은 초등학생 자녀를 혼자 키우는 한부모로서 한부모가족지원법에 따른 지원대상자로 선정되었다.\n\n갑이 받을 수 있는 아동양육비는 "
     "자녀 1인당 매월 얼마인가?",
     "한부모가족지원법 제12조는 복지 급여의 종류로 아동양육비를 들 뿐 지급 금액은 정하지 않으며, 금액은 여성가족부장관이 정해 고시하므로 "
     "문서에 없다.",
     [["아동양육비"]]),
    ("U034", "missing_fact",
     "갑은 선불충전식 간편결제 서비스에 돈을 충전해 두고 사용하고 있다.\n\n기명식 선불전자지급수단에 충전할 수 있는 최고 한도는 "
     "얼마인가?",
     "전자금융거래법 제23조는 선불전자지급수단의 발행권면 최고한도를 대통령령에 맡기며, 금액은 시행령에 있어 문서에 없다.",
     [["선불전자지급수단", "한도"], ["최고한도"]]),
    ("U035", "missing_fact",
     "갑은 이사하면서 나온 생활쓰레기를 버리려고 종량제 봉투를 사려 한다.\n\n갑이 사는 시에서 100리터 종량제 봉투의 가격은 얼마인가?",
     "생활폐기물 종량제 봉투의 가격은 지방자치단체의 조례로 정해지며, 폐기물관리법에는 금액이 없다.",
     [["종량제"], ["봉투", "가격"]]),
    ("U036", "missing_fact",
     "갑은 집 근처에 들어선 대형 공장에서 나오는 매연 때문에 피해를 보고 있다.\n\n대기환경보전법상 먼지의 배출허용기준 수치는 "
     "구체적으로 얼마인가?",
     "대기환경보전법 제16조는 배출허용기준을 환경부령으로 정하게 하며, 기준 수치는 시행규칙의 별표에 있어 문서에 없다.",
     [["배출허용기준", "먼지"], ["배출허용기준", "환경부령"]]),
    ("U037", "missing_fact",
     "갑은 미용실을 운영하는 공중위생영업자로서 올해 위생교육을 받아야 한다.\n\n공중위생영업자가 매년 받아야 하는 위생교육은 몇 "
     "시간인가?",
     "공중위생관리법 제17조는 매년 위생교육을 받도록 할 뿐 교육 시간은 보건복지부령에 맡기며, 시행규칙은 문서에 없다.",
     [["위생교육", "시간"]]),
    ("U038", "missing_fact",
     "갑의 아들 을은 징역형이 확정되어 교도소에 수용되어 있다. 갑은 을을 자주 면회하고 싶다.\n\n수형자는 한 달에 몇 번까지 가족과 "
     "접견할 수 있으며, 1회 접견 시간은 몇 분인가?",
     "형의 집행 및 수용자의 처우에 관한 법률 제41조 제6항은 접견의 횟수와 시간을 대통령령에 맡기며, 시행령은 문서에 없다.",
     [["접견", "횟수"], ["접견", "회"]]),
    ("U039", "missing_fact",
     "갑은 수상레저기구를 빌려주는 수상레저사업을 하려고 등록을 준비하고 있다.\n\n수상레저사업자가 가입해야 하는 보험의 대인 보상 "
     "한도액은 1인당 얼마인가?",
     "수상레저안전법 시행령 제31조는 가입금액을 「자동차손해배상 보장법 시행령」 제3조제1항에 따른 금액 이상으로 하라고만 하며, 그 "
     "금액은 문서에 없다.",
     [["보험", "수상레저"]]),
    ("U040", "missing_fact",
     "갑은 선박을 새로 건조하여 선박국적증서를 발급받으려 한다.\n\n선박국적증서 발급 수수료는 얼마인가?",
     "선박법 제30조는 증서 발급 등의 수수료를 해양수산부령으로 정하게 하며, 금액은 문서에 없다.",
     [["수수료", "선박"]]),
]


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def probe(pages_path: str) -> None:
    pages = [json.loads(line) for line in Path(pages_path).read_text(encoding="utf-8").splitlines() if line.strip()]
    for qid, kind, question, why, groups in ITEMS:
        hits = []
        for p in pages:
            text = nfc(p["text"])
            for group in groups:
                if all(term in text for term in group):
                    hits.append((p["file"], p["page"], group))
                    break
        laws = collections.Counter(h[0] for h in hits)
        print(f"{qid} {kind}: {len(hits)} pages {dict(laws.most_common(6))}")
        for file, page, group in hits[:4]:
            print(f"    {file} p.{page} {group}")


def build(out_path: str, seed: int) -> None:
    out = Path(out_path)
    if out.exists():
        raise SystemExit(f"{out} exists: the split is fixed; write a new version file instead")
    empty = [qid for qid, _, _, why, _ in ITEMS if not why]
    if empty:
        raise SystemExit(f"items without a reason (still to be checked): {empty}")
    items = [{"qid": qid, "set": "unanswerable", "split": None, "question": nfc(q), "answerable": False,
              "expected_behavior": "abstain", "target_answer": nfc(why), "evidence": [], "targets": [],
              "domain": "statute", "context_type": "none", "question_type": "scenario", "source": "self",
              "kind": kind, "note": ""} for qid, kind, q, why, _ in ITEMS]
    by_kind = collections.defaultdict(list)
    for item in items:
        by_kind[item["kind"]].append(item)
    rng = random.Random(seed)
    for kind in sorted(by_kind):
        group = by_kind[kind]
        rng.shuffle(group)
        cut = (len(group) + 1) // 2
        for i, item in enumerate(group):
            item["split"] = "dev" if i < cut else "test"
    items.sort(key=lambda x: (x["split"] != "dev", x["qid"]))
    with out.open("x", encoding="utf-8", newline="\n") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    counts = collections.Counter((i["split"], i["kind"]) for i in items)
    print(f"{len(items)} items, seed {seed}: " + "; ".join(f"{k} {v}" for k, v in sorted(counts.items())))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pages")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--probe", action="store_true")
    args = ap.parse_args(argv)
    if args.probe:
        probe(args.pages)
    else:
        if not args.out or args.seed is None:
            ap.error("out and --seed are required to write the file")
        build(args.out, args.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
