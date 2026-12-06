TEXT = {
    "en": {
        "data_none": "No cleaned dataset is connected to this project yet.",
        "data_fail": "Only {rows} rows, too few to train and test a model.",
        "data_warn": "{rows} rows and {columns} columns: enough to start, but small.",
        "data_pass": "{rows} rows and {columns} columns.",
        "target_pass": "The target is the column {column}.",
        "target_fail": (
            'No column in the data matches the target "{target}". It has to be recorded before a '
            "model can learn it."
        ),
        "target_empty": "The problem statement does not define a target variable.",
        "history_no_date": "There is no date column, so the length of the history cannot be measured.",
        "history_forecast_pass": (
            "{days} days of history ({start} to {end}) covering {seasons} Hajj seasons."
        ),
        "history_forecast_warn": (
            "{days} days of history covering {seasons} Hajj season(s). One season is the minimum; "
            "two or more are better."
        ),
        "history_forecast_fail": (
            "Only {days} days of history, less than one Hijri year, so the seasonal pattern cannot "
            "be learned."
        ),
        "history_class_pass": "{days} days of history ({start} to {end}).",
        "history_class_warn": (
            "{days} days of history, about six months, so results may not hold across the whole year."
        ),
        "history_class_fail": (
            "Only {days} days of history; at least 12 months are needed to judge a model fairly."
        ),
        "features_none": "Apart from the date and the target there are no columns to learn from.",
        "features_note": "{count} input columns ({names}) with {missing}% missing cells.",
        "features_calendar": (
            "Hijri calendar features (day of Dhu al-Hijjah, Ramadan) and past values are added automatically."
        ),
        "features_high_missing": "Missing values are high and must be fixed first.",
        "fit_pass": (
            "The decision to improve, who makes it and how often are all defined, so a model's "
            "output has a clear place to go."
        ),
        "fit_warn": (
            "It is not yet clear who uses the result or how often, so a model's output has no clear"
            " place to go."
        ),
        "rule_hint": (
            'When {cause} is "{value}", {outcome} is "{result}" in {share}% of {rows} rows. A '
            "simple rule explains this without AI."
        ),
        "rule_hint_text": (
            'Flag every record where {cause} is "{value}" as soon as it arrives and act on it '
            "straight away, for example by telling the applicant what is missing."
        ),
        "rule_forecast": (
            "Using the value from the same Hijri day last year is a sensible rule; a model has to "
            "clearly beat it to be worth building."
        ),
        "rule_forecast_text": "Plan with last year's value for the same Hijri day.",
        "rule_class": "Always predicting the most common outcome is the rule to beat.",
        "rule_class_text": (
            "Keep the current process and record the outcome in its own column so it can be measured."
        ),
        "rule_none": "No simple rule was found that would solve this as well as a model.",
        "llm_failed": "Claude could not be reached, so this was judged with fixed rules.",
        "baseline_go": (
            "{label}: MAE {value} against {naive} for the naive seasonal baseline ({percent}% lower)."
        ),
        "baseline_go_f1": (
            "{label}: F1 {value} against {naive} for always predicting the most common outcome."
        ),
        "baseline_rule": "No model: the rule alternative is enough.",
        "baseline_weak": "No model clearly beats the naive baseline ({naive}); keep the simple rule.",
        "baseline_more_data": "Start with the naive baseline once the missing data is collected.",
        "lim_stand_in": (
            "These results come from a synthetic stand-in dataset until the Data module connects "
            "the client's cleaned data."
        ),
        "lim_staffing": (
            "Tali'a forecasts patient demand, not staffing. Turning visits into staff numbers needs"
            " the client's staffing rules (for example, patients per nurse per shift)."
        ),
        "lim_per_day": (
            "The data has one row per {group} per day, so the forecasts are per day, not per shift."
        ),
        "lim_season": (
            "The data covers only a short window around Hajj in each season, so the models learn from"
            " earlier seasons: the day of the season, each series, and the season's total number of pilgrims"
            " (published by GASTAT). The pilgrim total of the season being forecast is treated as known in"
            " advance, as in the season's plan; here the published count stands in for it."
        ),
        "lim_holdout": (
            "Holdout: {start} to {end} ({rows} rows). Every forecast uses only data at least "
            "{horizon} days old."
        ),
        "lim_holdout_class": "Holdout: the latest 20% of records ({rows} rows, {start} to {end}).",
        "lim_prophet": (
            "Prophet is refitted every {block} days, so some of its forecasts use data older than "
            "{horizon} days."
        ),
        "lim_model": "{reason}",
        "lim_insufficient": "The models could not be run: {reason}",
        "next_target": (
            'Agree the target "{target}" with the decision maker and start recording it in its own column.'
        ),
        "next_history": (
            "Collect at least 12 months of records (two Hajj seasons for seasonal forecasts), then "
            "run this assessment again."
        ),
        "next_rule": "Put the rule in place now and count how many cases it catches each week.",
        "next_staffing": (
            "Agree the staffing rule (patients per nurse per shift) with the client before turning "
            "forecasts into rosters."
        ),
        "next_review": (
            "Review the forecasts for the last Hajj season with two people who know the operation "
            "before relying on them."
        ),
        "next_real_data": (
            "Run this assessment again on the client's cleaned data once the Data module is connected."
        ),
        "next_weak": (
            "Keep the simple rule and revisit when more history or better input columns are available."
        ),
        "next_data": "Upload and clean the client's data, then run this assessment again.",
    },
    "ar": {
        "data_none": "لا توجد بيانات منظفة مرتبطة بهذا المشروع بعد.",
        "data_fail": "عدد الصفوف {rows} فقط، وهذا لا يكفي لتدريب نموذج واختباره.",
        "data_warn": "عدد الصفوف {rows} وعدد الأعمدة {columns}: تكفي للبدء لكنها قليلة.",
        "data_pass": "عدد الصفوف {rows} وعدد الأعمدة {columns}.",
        "target_pass": "المتغير المستهدف هو العمود {column}.",
        "target_fail": (
            "لا يوجد عمود في البيانات يطابق المتغير المستهدف «{target}». يجب تسجيله قبل أن يتعلمه أي نموذج."
        ),
        "target_empty": "لم يحدد تعريف المشكلة متغيرًا مستهدفًا.",
        "history_no_date": "لا يوجد عمود تاريخ، لذا لا يمكن قياس طول السجل.",
        "history_forecast_pass": (
            "طول السجل بالأيام {days} (من {start} إلى {end})، وعدد مواسم الحج المغطاة {seasons}."
        ),
        "history_forecast_warn": (
            "طول السجل بالأيام {days}، وعدد مواسم الحج المغطاة {seasons}. موسم واحد هو الحد الأدنى،"
            " والأفضل موسمان أو أكثر."
        ),
        "history_forecast_fail": (
            "طول السجل بالأيام {days} فقط، أقل من سنة هجرية، فلا يمكن تعلم النمط الموسمي."
        ),
        "history_class_pass": "طول السجل بالأيام {days} (من {start} إلى {end}).",
        "history_class_warn": "طول السجل بالأيام {days}، نحو ستة أشهر، فقد لا تصمد النتائج على مدار السنة.",
        "history_class_fail": (
            "طول السجل بالأيام {days} فقط؛ نحتاج 12 شهرًا على الأقل للحكم على أي نموذج بإنصاف."
        ),
        "features_none": "لا توجد أعمدة يمكن التعلم منها غير التاريخ والمتغير المستهدف.",
        "features_note": "عدد الأعمدة المدخلة {count} ({names})، ونسبة الخلايا الناقصة {missing}%.",
        "features_calendar": "تضاف تلقائيًا خصائص التقويم الهجري (يوم ذي الحجة، رمضان) والقيم السابقة.",
        "features_high_missing": "نسبة القيم الناقصة مرتفعة ويجب معالجتها أولًا.",
        "fit_pass": "القرار المطلوب تحسينه ومن يتخذه وكم مرة يُتخذ كلها محددة، فلمخرجات النموذج مكان واضح.",
        "fit_warn": "ليس واضحًا بعد من يستخدم النتيجة ولا كم مرة، فلا مكان واضحًا لمخرجات النموذج.",
        "rule_hint": (
            "عندما تكون قيمة {cause} «{value}» تكون قيمة {outcome} «{result}» في {share}% من الصفوف"
            " (عددها {rows}). قاعدة بسيطة تفسر ذلك دون ذكاء اصطناعي."
        ),
        "rule_hint_text": (
            "ضع علامة على كل سجل تكون فيه قيمة {cause} «{value}» فور وصوله وتصرف فيه مباشرة، مثل "
            "إبلاغ المتقدم بما ينقصه."
        ),
        "rule_forecast": (
            "استخدام قيمة اليوم الهجري نفسه في العام الماضي قاعدة معقولة، ويجب أن يتفوق عليها "
            "النموذج بوضوح ليستحق البناء."
        ),
        "rule_forecast_text": "خطط بقيمة اليوم الهجري نفسه من العام الماضي.",
        "rule_class": "توقع النتيجة الأكثر تكرارًا دائمًا هو القاعدة التي يجب التفوق عليها.",
        "rule_class_text": "استمر في الإجراء الحالي وسجل النتيجة في عمود خاص بها حتى يمكن قياسها.",
        "rule_none": "لم نجد قاعدة بسيطة تحل المشكلة بجودة النموذج.",
        "llm_failed": "تعذر الوصول إلى Claude، لذا قُيّم هذا البند بقواعد ثابتة.",
        "baseline_go": (
            "{label}: متوسط الخطأ المطلق {value} مقابل {naive} للخط الأساسي الموسمي البسيط (أقل "
            "بنسبة {percent}%)."
        ),
        "baseline_go_f1": (
            "{label}: مقياس F1 يساوي {value} مقابل {naive} لتوقع النتيجة الأكثر تكرارًا دائمًا."
        ),
        "baseline_rule": "لا حاجة لنموذج: البديل القائم على قاعدة يكفي.",
        "baseline_weak": (
            "لا يتفوق أي نموذج بوضوح على الخط الأساسي البسيط ({naive})؛ استمر بالقاعدة البسيطة."
        ),
        "baseline_more_data": "ابدأ بالخط الأساسي البسيط بعد جمع البيانات الناقصة.",
        "lim_stand_in": (
            "هذه النتائج مبنية على بيانات بديلة اصطناعية إلى أن تربط وحدة البيانات بيانات العميل المنظفة."
        ),
        "lim_staffing": (
            "تتنبأ طليعة بعدد المرضى لا بعدد الموظفين. تحويل الزيارات إلى أعداد موظفين يحتاج قواعد "
            "التوظيف لدى العميل (مثل عدد المرضى لكل ممرض في المناوبة)."
        ),
        "lim_per_day": "في البيانات صف واحد لكل {group} في اليوم، لذا التوقعات يومية وليست لكل مناوبة.",
        "lim_season": (
            "تغطي البيانات فترة قصيرة حول الحج في كل موسم فقط، لذا تتعلم النماذج من المواسم السابقة:"
            " يوم الموسم، وكل سلسلة بيانات، وإجمالي عدد الحجاج في الموسم"
            " (كما تنشره الهيئة العامة للإحصاء). يُعامَل إجمالي"
            " حجاج الموسم المراد توقعه على أنه معروف مسبقًا كما في خطة الموسم، ويحل محله هنا العدد المنشور."
        ),
        "lim_holdout": (
            "فترة الاختبار: من {start} إلى {end} (عدد الصفوف {rows}). كل توقع يستخدم بيانات مضى "
            "عليها {horizon} يومًا على الأقل."
        ),
        "lim_holdout_class": "فترة الاختبار: آخر 20% من السجلات (عدد الصفوف {rows}، من {start} إلى {end}).",
        "lim_prophet": (
            "يعاد تدريب Prophet مرة كل {block} يومًا، لذا تستخدم بعض توقعاته بيانات أقدم من {horizon} يومًا."
        ),
        "lim_model": "لم يُقيَّم أحد النماذج: {reason}",
        "lim_insufficient": "تعذر تشغيل النماذج: {reason}",
        "next_target": "اتفق مع صاحب القرار على المتغير المستهدف «{target}» وابدأ تسجيله في عمود خاص به.",
        "next_history": "اجمع سجلات 12 شهرًا على الأقل (موسمي حج للتوقعات الموسمية) ثم أعد هذا التقييم.",
        "next_rule": "طبق القاعدة الآن واحسب عدد الحالات التي تلتقطها كل أسبوع.",
        "next_staffing": (
            "اتفق مع العميل على قاعدة التوظيف (عدد المرضى لكل ممرض في المناوبة) قبل تحويل التوقعات "
            "إلى جداول مناوبات."
        ),
        "next_review": "راجع توقعات موسم الحج الماضي مع شخصين يعرفان العمل جيدًا قبل الاعتماد عليها.",
        "next_real_data": "أعد هذا التقييم على بيانات العميل المنظفة بعد ربط وحدة البيانات.",
        "next_weak": "استمر بالقاعدة البسيطة وأعد التقييم عند توفر سجل أطول أو أعمدة أفضل.",
        "next_data": "ارفع بيانات العميل ونظفها ثم أعد هذا التقييم.",
    },
}


def say(locale, key, **values):
    table = TEXT.get(locale) or TEXT["en"]
    template = table.get(key) or TEXT["en"][key]
    return template.format(**values)
