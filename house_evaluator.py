# -*- coding: utf-8 -*-
"""
陽宅風水選址與評估工具 (house_evaluator.py)
專為蔡德耕 (TK) 先生（巽木命 / 東四命）設計的購屋風水診斷系統。
"""

import os
import argparse
import sys
from datetime import datetime

# TK 先生的八宅命卦參數
TK_NAME = "蔡德耕 (TK)"
TK_GUA = "巽卦"
TK_GROUP = "東四命"
TK_FENGSHUI_MAP = {
    "北": {"status": "吉", "star": "生氣 (大吉)", "element": "木", "score": 10},
    "東": {"status": "吉", "star": "延年 (中吉)", "element": "金", "score": 8},
    "南": {"status": "吉", "star": "天醫 (次吉)", "element": "土", "score": 8},
    "東南": {"status": "吉", "star": "伏位 (小吉)", "element": "木", "score": 6},
    "西": {"status": "凶", "star": "禍害 (小凶)", "element": "土", "score": 2},
    "西北": {"status": "凶", "star": "六煞 (中凶)", "element": "水", "score": 2},
    "西南": {"status": "凶", "star": "五鬼 (大凶)", "element": "火", "score": 1},
    "東北": {"status": "凶", "star": "絕命 (至凶)", "element": "金", "score": 0}
}

# 2026 丙午年九宮飛星分佈與對應影響
STAR_2026 = {
    "北": {"star": "五黃廉貞星", "status": "至凶", "desc": "流年災劫位，主病痛、意外、系統性崩潰。最忌動土與大門。"},
    "東南": {"star": "二黑巨門星", "status": "大凶", "desc": "流年病符位，主慢性病、精神抑鬱。忌做主臥。"},
    "東": {"star": "三碧祿存星", "status": "小凶", "desc": "流年爭執位，主口舌是非、小人干擾。"},
    "東北": {"star": "七赤破軍星", "status": "小凶", "desc": "流年賊星位，主破財、官非。"},
    "中宮": {"star": "一白貪狼星", "status": "吉", "desc": "流年桃花位，主文昌、人緣、事業拓展。"},
    "西": {"star": "八白左輔星", "status": "大吉", "desc": "流年正財位，主置產、加薪、穩定財源。"},
    "西北": {"star": "九紫右弼星", "status": "特吉", "desc": "流年喜慶位，主喜事、升遷、正能量共振。"},
    "南": {"star": "六白武曲星", "status": "吉", "desc": "流年偏財位，主權力、驛馬、橫財。"},
    "西南": {"star": "四綠文曲星", "status": "吉", "desc": "流年文昌位，主學業、考試、企劃創新。"}
}

def clean_direction(dir_str):
    """將輸入的方向標準化"""
    dir_str = dir_str.strip()
    if "南" in dir_str and "東" in dir_str:
        return "東南"
    elif "南" in dir_str and "西" in dir_str:
        return "西南"
    elif "北" in dir_str and "東" in dir_str:
        return "東北"
    elif "北" in dir_str and "西" in dir_str:
        return "西北"
    elif "東" in dir_str:
        return "東"
    elif "西" in dir_str:
        return "西"
    elif "南" in dir_str:
        return "南"
    elif "北" in dir_str:
        return "北"
    return dir_str

def calculate_fengshui(name, facing, door, bedroom, kitchen, shas, lighting):
    f_clean = clean_direction(facing)
    d_clean = clean_direction(door)
    b_clean = clean_direction(bedroom)
    k_clean = clean_direction(kitchen)

    # 1. 八宅明鏡得分 (滿分 40)
    bazhai_score = 0
    bazhai_details = []

    # 房屋座向 (巽木命喜東四宅：坎-坐北、離-坐南、震-坐東、巽-坐東南)
    is_east_house = False
    if f_clean in ["南", "北", "西", "西北"]:
        is_east_house = True
        bazhai_score += 15
        bazhai_details.append(f"🏠 房屋朝向【{facing}】屬於 **東四宅**，與您的巽木命磁場高度共振！ (+15分)")
    else:
        bazhai_score += 5
        bazhai_details.append(f"🏠 房屋朝向【{facing}】屬於 **西四宅**，與您的巽木命存在輕微磁場排斥。 (+5分)")

    # 大門方位吉凶
    d_info = TK_FENGSHUI_MAP.get(d_clean, {"status": "凶", "star": "未知", "score": 2})
    bazhai_score += d_info["score"] * 1.5
    bazhai_details.append(f"🚪 大門位於【{door}】({d_info['star']})：開門吸納「{d_info['status']}氣」。 (+{d_info['score'] * 1.5:.1f}分)")

    # 主臥室方位吉凶
    b_info = TK_FENGSHUI_MAP.get(b_clean, {"status": "凶", "star": "未知", "score": 2})
    bazhai_score += b_info["score"] * 0.75
    bazhai_details.append(f"🛏️ 主臥位於【{bedroom}】({b_info['star']})：為睡眠修復提供「{b_info['status']}氣」保障。 (+{b_info['score'] * 0.75:.1f}分)")

    # 廚房方位 (廚房宜在凶方壓煞，灶口向吉方)
    k_info = TK_FENGSHUI_MAP.get(k_clean, {"status": "凶", "star": "未知", "score": 2})
    if k_info["status"] == "凶":
        bazhai_score += 2.5
        bazhai_details.append(f"🍳 廚房位於【{kitchen}】({k_info['star']})：成功「坐凶壓煞」，避免燒毀家中吉氣！ (+2.5分)")
    else:
        bazhai_score += 0.5
        bazhai_details.append(f"🍳 廚房位於【{kitchen}】({k_info['star']})：廚房落在吉方，容易「火燒吉位」，略微耗損家運。 (+0.5分)")

    # 2. 2026 流年飛星得分 (滿分 30)
    star_score = 30
    star_details = []

    # 大門是否沖流年凶星
    d_star = STAR_2026.get(d_clean, {"star": "未知星", "status": "平"})
    if d_clean == "北":
        star_score -= 15
        star_details.append(f"🛑 警報！2026 大門直對【正北方 (五黃廉貞星)】：流年大凶星直沖氣口，極易引爆意外與健康危機！ (-15分)")
    elif d_clean == "東南":
        star_score -= 10
        star_details.append(f"⚠️ 警告！2026 大門直對【東南方 (二黑病符星)】：流年病符星臨門，今年家庭成員易生慢性病。 (-10分)")
    elif d_star["status"] in ["特吉", "大吉", "吉"]:
        star_details.append(f"✨ 流年吉照！2026 大門位於【{d_clean} ({d_star['star']})】：吸納流年吉慶財氣。")

    # 主臥是否沖流年凶星
    b_star = STAR_2026.get(b_clean, {"star": "未知星", "status": "平"})
    if b_clean == "北":
        star_score -= 10
        star_details.append(f"🛑 警報！2026 主臥位於【正北方 (五黃廉貞星)】：睡眠磁場嚴重受損，今年不可在北方動土！ (-10分)")
    elif b_clean == "東南":
        star_score -= 8
        star_details.append(f"⚠️ 警告！2026 主臥位於【東南方 (二黑病符星)】：主臥落於病符位，易感冒、失眠、精神萎靡。 (-8分)")
    elif b_star["status"] in ["特吉", "大吉", "吉"]:
        star_details.append(f"✨ 流年護持！2026 主臥位於【{b_clean} ({b_star['star']})】：利於流年身心調和。")

    # 3. 巒頭外煞與採光評分 (滿分 30)
    env_score = 30
    env_details = []

    # 採光通風 (滿分 15)
    light_score = min(max(lighting, 1), 5) * 3
    env_score -= (15 - light_score)
    env_details.append(f"☀️ 房屋採光與通風等級：{light_score/3:.0f}/5。評分：+{light_score}分。")

    # 巒頭外煞扣分
    sha_list = [s.strip() for s in shas.split(",") if s.strip()]
    has_shas = False
    for sha in sha_list:
        if "路沖" in sha:
            env_score -= 10
            env_details.append(f"🔪 發現【路沖煞】：外部強烈氣流直沖，對庚金魁罡造成暴躁干涉。 (-10分)")
            has_shas = True
        elif "壁刀" in sha:
            env_score -= 8
            env_details.append(f"🔪 發現【壁刀煞】：鄰樓牆角切入，氣流亂流干涉，影響心肺健康。 (-8分)")
            has_shas = True
        elif "反弓" in sha:
            env_score -= 8
            env_details.append(f"🔪 發現【反弓煞】：道路/河流弧度反拉，離心力干涉，財氣易漏。 (-8分)")
            has_shas = True
        elif sha and sha != "無" and sha != "無煞":
            env_score -= 5
            env_details.append(f"⚠️ 發現外部雜煞【{sha}】：對微氣候與視覺心理產生干涉。 (-5分)")
            has_shas = True

    if not has_shas:
        env_details.append("🍀 外部格局清爽，視線範圍無明亮煞氣直沖。 (+15分)")

    # 總得分計算
    total_score = max(bazhai_score + star_score + env_score, 0)
    total_score = min(total_score, 100)

    # 評級分類
    if total_score >= 85:
        rating = "🥇 極力推薦 (宇宙超頻共振宅)"
        rating_desc = "這是一間與您的巽木命磁場完美契合、2026年流年大吉、且無重大外煞的頂級住宅！能為您帶來強大事業動能與身心平穩。"
    elif total_score >= 70:
        rating = "🥈 適合居住 (中規中矩和諧宅)"
        rating_desc = "整體磁場和諧，雖有部分小瑕疵或流年飛星干涉，但皆屬於可透過室內家具佈局、綠植或風水擺飾化解的範疇。非常值得考慮！"
    elif total_score >= 55:
        rating = "🥉 勉力入住 (磁場干涉較多)"
        rating_desc = "房屋與您的本命卦有較多相剋，或大門/主臥沖犯 2026 五黃煞、二黑煞，亦或有壁刀等外煞。若要購買，必須在裝潢期進行深度的風水工程化解。"
    else:
        rating = "❌ 強烈避開 (磁場混亂損耗宅)"
        rating_desc = "此房屋座向與您的本命卦嚴重排斥，大門直沖五黃煞，且伴隨嚴重巒頭煞氣。居住後極易導致運算過載、健康損耗與意外，強烈建議放棄！"

    return {
        "name": name,
        "facing": facing,
        "door": door,
        "bedroom": bedroom,
        "kitchen": kitchen,
        "shas": shas,
        "lighting": lighting,
        "scores": {
            "total": total_score,
            "bazhai": bazhai_score,
            "star": star_score,
            "env": env_score
        },
        "rating": rating,
        "rating_desc": rating_desc,
        "bazhai_details": bazhai_details,
        "star_details": star_details,
        "env_details": env_details,
        "f_clean": f_clean,
        "d_clean": d_clean,
        "b_clean": b_clean,
        "k_clean": k_clean
    }

def generate_report(res):
    output_dir = "fengshui_evaluations"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    safe_name = "".join([c for c in res["name"] if c.isalnum() or c in ["-", "_"]]).rstrip()
    file_path = os.path.join(output_dir, f"eval_{safe_name}.md")

    alert_type = "NOTE"
    if res["scores"]["total"] >= 85:
        alert_type = "TIP"
    elif res["scores"]["total"] >= 70:
        alert_type = "NOTE"
    elif res["scores"]["total"] >= 55:
        alert_type = "WARNING"
    else:
        alert_type = "CAUTION"

    # 生成風水化解攻略
    remedies = []
    if "五黃" in "".join(res["star_details"]):
        remedies.append("* **正北方 (五黃煞) 化解**：在正北區域掛一個**銅製風鈴**或擺放**六枚乾隆銅錢**。今年切記不可在該處釘釘子、敲打或動土。")
    if "二黑" in "".join(res["star_details"]):
        remedies.append("* **東南方 (二黑病符) 化解**：在主臥室東南角掛一個**天然葫蘆**或放置一個**銅葫蘆**，利用銅器（金）來洩掉二黑（土）的病氣。")
    if "壁刀" in "".join(res["env_details"]):
        remedies.append("* **壁刀煞化解**：在面對對面牆角的窗台或陽台，擺放兩盆**茂密的常綠植物（如虎尾蘭）**，窗戶上安裝**反射鏡或山海鎮**。")
    if "路沖" in "".join(res["env_details"]):
        remedies.append("* **路沖煞化解**：在玄關大門內設置一個**不透光的玄關實牆櫃**，避免氣流直沖客廳。陽台可加裝**厚重防光窗簾**。")
    
    if not remedies:
        remedies.append("* **一般維護**：此屋風水極佳，日常只需保持明財位（大門 45 度斜對角）乾淨明亮，種植一盆綠意盎然的發財樹即可！")

    remedy_text = "\n".join(remedies)

    # 在 f-string 外面做好 "\n".join 的動作，避免 f-string expression part cannot include a backslash
    bazhai_details_text = "\n".join([f"  {detail}" for detail in res['bazhai_details']])
    
    if res['star_details']:
        star_details_text = "\n".join([f"  {detail}" for detail in res['star_details']])
    else:
        star_details_text = "  🍀 大門與主臥成功避開 2026 流年五黃煞與二黑病符煞，磁場穩固！"
        
    env_details_text = "\n".join([f"  {detail}" for detail in res['env_details']])

    markdown_content = f"""# 🏡 陽宅風水房屋選址評估報告 —— {res['name']}

> **「人因宅而立，宅因人而存，人宅相扶，感通天地。」**
> 本評估報告專為 **{TK_NAME}** 先生客製化運算。結合您的 **巽木命 (東四命)** 本命磁場與 **2026 丙午年** 空間飛星矩陣。

---

## 📊 綜合風水指數：`{res['scores']['total']} / 100`

> [!{alert_type}]
> ### 🎯 評估結論：{res['rating']}
> **{res['rating_desc']}**

---

## 🔮 房屋基礎參數代碼
* **評估房屋**：{res['name']}
* **測量時間**：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
* **房屋朝向**：朝 {res['facing']}
* **大門方位**：{res['door']}
* **主臥方位**：{res['bedroom']}
* **廚房方位**：{res['kitchen']}
* **採光通風**：{res['lighting']} / 5
* **外部沖煞**：{res['shas'] if res['shas'] else '無'}

---

## 🧬 三大維度深度診斷

### 1. ☯️ 八宅明鏡本命共振 (得分: `{res['scores']['bazhai']} / 40`)
本維度評估房屋的靜態格局是否與您的 **巽木東四命** 磁場和諧相生。
{bazhai_details_text}

### 2. 📅 2026 丙午流年飛星局 (得分: `{res['scores']['star']} / 30`)
本維度評估大門與主臥室在 2026 年是否沖犯流年五黃煞、二黑病符煞等時空變動干涉。
{star_details_text}

### 3. 🔪 巒頭外煞與微氣候 (得分: `{res['scores']['env']} / 30`)
本維度評估住宅外部的道路、鄰舍物理干涉，以及室內採光與氣流循環。
{env_details_text}

---

## 🛠️ 賽博風水超頻化解與佈局攻略
針對本案的風水瑕疵，建議在裝潢或入住時啟動以下化解協議：

{remedy_text}

---
[⬅️ 返回 README說明](README.md)
"""

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(markdown_content)
        return file_path
    except Exception as e:
        print(f"[Error] Failed to write report: {str(e)}", file=sys.stderr)
        return None

def main():
    parser = argparse.ArgumentParser(description="陽宅風水房屋選址評估工具")
    parser.add_argument("--name", type=str, required=True, help="房屋名稱/編號")
    parser.add_argument("--facing", type=str, required=True, help="房屋朝向 (例如: 朝南, 朝東南 等)")
    parser.add_argument("--door", type=str, required=True, help="大門所在方位 (例如: 北, 東南 等)")
    parser.add_argument("--bedroom", type=str, required=True, help="主臥室所在方位")
    parser.add_argument("--kitchen", type=str, required=True, help="廚房所在方位")
    parser.add_argument("--shas", type=str, default="無煞", help="外部沖煞，多個用逗號隔開 (例如: 壁刀煞,路沖)")
    parser.add_argument("--lighting", type=int, default=4, help="採光與通風評分 (1-5)")

    args = parser.parse_args()

    # 計算風水
    result = calculate_fengshui(
        args.name,
        args.facing,
        args.door,
        args.bedroom,
        args.kitchen,
        args.shas,
        args.lighting
    )

    # 生成報告
    report_path = generate_report(result)

    if report_path:
        print(f"[OK] Success evaluated house {args.name}!")
        print(f"[Score] {result['scores']['total']} / 100")
        print(f"[Path] {report_path}")

if __name__ == "__main__":
    main()
