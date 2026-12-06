# almanac_core.py
from datetime import datetime, timedelta
from functools import lru_cache
from lunar_python import Lunar, Solar
from lunar_python.util import HolidayUtil

SPECIAL_DAYS = {
    (1, 1): "元旦", (2, 14): "情人节", (3, 8): "妇女节", (3, 12): "植树节",
    (4, 1): "愚人节", (5, 1): "劳动节", (5, 4): "青年节", (6, 1): "儿童节",
    (7, 1): "建党节", (8, 1): "建军节", (9, 10): "教师节", (10, 1): "国庆节",
    (12, 25): "圣诞节", (12, 4): "国家宪法日",
    (5, 12): "汶川地震纪念日", (7, 7): "卢沟桥事变", (9, 18): "九一八事变",
    (12, 13): "国家公祭日"
}

YI_ITEMS = ("嫁娶", "搬家", "开市", "出行", "动土", "安葬", "祭祀", "祈福", "订盟", "纳采", "入学", "求医", "修造", "入宅", "交易", "立券")
WEEKDAYS_CN = ("星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日")
WEEKDAYS_SHORT = ("一", "二", "三", "四", "五", "六", "日")

ZHI_SHENGXIAO = {"子":"鼠","丑":"牛","寅":"虎","卯":"兔","辰":"龙","巳":"蛇","午":"马","未":"羊","申":"猴","酉":"鸡","戌":"狗","亥":"猪"}
LIUHE = {"子":"丑","丑":"子","寅":"亥","卯":"戌","辰":"酉","巳":"申","午":"未","未":"午","申":"巳","酉":"辰","戌":"卯","亥":"寅"}
SANHE = {"申":("子","辰"),"子":("申","辰"),"辰":("申","子"),"亥":("卯","未"),"卯":("亥","未"),"未":("亥","卯"),"寅":("午","戌"),"午":("寅","戌"),"戌":("寅","午"),"巳":("酉","丑"),"酉":("巳","丑"),"丑":("巳","酉")}

class AlmanacCore:
    @staticmethod
    @lru_cache(maxsize=2048)
    def get_day_data(year, month, day):
        solar = Solar.fromYmd(year, month, day)
        lunar = solar.getLunar()
        day_zhi = lunar.getDayZhi()
        te_ji = ZHI_SHENGXIAO.get(LIUHE.get(day_zhi, ""), "")
        ci_ji = "、".join(ZHI_SHENGXIAO[z] for z in SANHE.get(day_zhi, ()) if z in ZHI_SHENGXIAO)
        ji_parts = []
        if te_ji: ji_parts.append(f"特吉：{te_ji}")
        if ci_ji: ji_parts.append(f"次吉：{ci_ji}")
        times = []
        for t in lunar.getTimes()[:12]:
            luck = t.getTianShenLuck()
            try: chong_short = f"{t.getGanZhi()[1]}冲{t.getChongShengXiao()}"
            except: chong_short = t.getChongDesc()
            times.append({"ganzhi":t.getGanZhi(),"min_hm":t.getMinHm(),"max_hm":t.getMaxHm(),"tianshen":t.getTianShen(),"luck":luck,"yi":"、".join(t.getYi()) if t.getYi() else "—","ji":"、".join(t.getJi()) if t.getJi() else "—","chong":chong_short,"sha":t.getSha()})
        festivals = []
        jq = lunar.getJieQi()
        if jq: festivals.append(jq)
        festivals.extend(lunar.getFestivals() or ())
        festivals.extend(solar.getFestivals() or ())
        if (month, day) in SPECIAL_DAYS: festivals.append(SPECIAL_DAYS[(month, day)])
        holiday_status, holiday_name, holiday_target = "", None, ""
        try:
            h = HolidayUtil.getHoliday(year, month, day)
            if h:
                name = h.getName()
                if h.isWork():
                    target = h.getTarget()
                    if target:
                        t_date = datetime.strptime(target, "%Y-%m-%d")
                        holiday_status, holiday_name, holiday_target = "班", name, f"补{t_date.month}月{t_date.day}日班"
                    else:
                        holiday_status, holiday_name, holiday_target = "班", name, "补班"
                else:
                    holiday_status, holiday_name = "休", name
        except: pass
        return {"year":year,"month":month,"day":day,"weekday":WEEKDAYS_CN[datetime(year,month,day).weekday()],"weekday_short":WEEKDAYS_SHORT[datetime(year,month,day).weekday()],"lunar_year_cn":lunar.getYearInChinese(),"lunar_month_cn":lunar.getMonthInChinese(),"lunar_day_cn":lunar.getDayInChinese(),"lunar_year_gz":lunar.getYearInGanZhi(),"lunar_month_gz":lunar.getMonthInGanZhi(),"lunar_day_gz":lunar.getDayInGanZhi(),"yi":lunar.getDayYi(),"ji":lunar.getDayJi(),"day_shengxiao":lunar.getDayShengXiao(),"day_chong_sx":lunar.getDayChongShengXiao(),"day_chong_desc":lunar.getDayChongDesc(),"day_sha":lunar.getDaySha(),"day_tai":lunar.getDayPositionTai(),"day_nayin":lunar.getDayNaYin(),"pengzu_gan":lunar.getPengZuGan(),"pengzu_zhi":lunar.getPengZuZhi(),"pos_cai":lunar.getDayPositionCaiDesc(),"pos_xi":lunar.getDayPositionXiDesc(),"pos_fu":lunar.getDayPositionFuDesc(),"ji_shengxiao":"    ".join(ji_parts),"times":times,"festivals":festivals,"holiday_status":holiday_status,"holiday_name":holiday_name,"holiday_target":holiday_target,"lunar_full":f"农历 {lunar.getYearInChinese()}年{lunar.getMonthInChinese()}月{lunar.getDayInChinese()}","bazi":f"{lunar.getYearInGanZhi()}年 · {lunar.getMonthInGanZhi()}月 · {lunar.getDayInGanZhi()}日","chong_full":f"{lunar.getDayShengXiao()}日冲{lunar.getDayChongShengXiao()}（{lunar.getDayChongDesc()}）","pos_full":f"财神{lunar.getDayPositionCaiDesc()} · 喜神{lunar.getDayPositionXiDesc()} · 福神{lunar.getDayPositionFuDesc()}"}

    @staticmethod
    @lru_cache(maxsize=512)
    def get_month_days(year, month):
        import calendar
        _, num_days = calendar.monthrange(year, month)
        result = []
        for day in range(1, num_days + 1):
            data = AlmanacCore.get_day_data(year, month, day)
            result.append({"day":day,"lunar_text":data["lunar_day_cn"],"festivals":data["festivals"],"holiday_status":data["holiday_status"],"holiday_target":data["holiday_target"],"weekday_short":data["weekday_short"]})
        return result

    @staticmethod
    def search_days(item, start_date, end_date):
        results = []
        d = start_date
        while d <= end_date:
            data = AlmanacCore.get_day_data(d.year, d.month, d.day)
            if any(item in x for x in data["yi"]):
                results.append({"date":d.strftime("%Y-%m-%d"),"weekday":data["weekday_short"],"lunar":f"农历{data['lunar_month_cn']}月{data['lunar_day_cn']}"})
            d += timedelta(days=1)
        return results
