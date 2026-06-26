"""
SURVEY APP - Тема №30: Отношение к системе баллов в образовании
Методическое пособие 2026
"""

import firebase_admin
from firebase_admin import credentials, firestore
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import re

# ============================================
# НАСТРОЙКА СТРАНИЦЫ (должна быть первой командой)
# ============================================
st.set_page_config(
    page_title="Опрос: Система баллов в образовании",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# ПОДКЛЮЧЕНИЕ К FIREBASE
# ============================================
KEY_PATH = os.getenv("FIREBASE_KEY", "serviceAccountKey.json")

# Инициализация Firebase
if not firebase_admin._apps:
    if not os.path.exists(KEY_PATH):
        st.error("❌ Ошибка: Файл serviceAccountKey.json не найден!")
        st.info("Пожалуйста, поместите файл с ключом в корневую папку проекта.")
        st.stop()
    try:
        cred = credentials.Certificate(KEY_PATH)
        firebase_admin.initialize_app(cred)
    except Exception as e:
        st.error(f"❌ Ошибка инициализации Firebase: {e}")
        st.stop()

db = firestore.client()

# ============================================
# ЗАГОЛОВОК И ОПИСАНИЕ
# ============================================
st.title("🎓 Отношение к системе баллов в образовании")
st.markdown("---")

col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("""
    ### 📊 Исследование мнения студентов о балльно-рейтинговой системе
    Ваше мнение поможет понять, насколько справедлива и эффективна 
    текущая система оценивания в вузе.

    *Ответы анонимны и используются только в учебных целях.*
    """)
with col2:
    st.info("⏱️ Время заполнения: ~3 минуты")

st.markdown("---")

# ============================================
# ФОРМА ОПРОСА
# ============================================
with st.form("survey_form_30"):
    st.subheader("📝 Раздел 1: Общая информация")

    # Базовые вопросы
    col1, col2, col3 = st.columns(3)

    with col1:
        age = st.number_input(
            "Ваш возраст",
            min_value=16,
            max_value=80,
            step=1,
            value=20,
            help="Укажите ваш полный возраст"
        )

    with col2:
        gender = st.selectbox(
            "Ваш пол",
            ["Мужской", "Женский", "Предпочитаю не указывать"],
            index=2
        )

    with col3:
        course = st.selectbox(
            "Курс обучения",
            ["1 курс", "2 курс", "3 курс", "4 курс", "Магистратура", "Аспирантура"],
            help="Ваш текущий курс в вузе"
        )

    st.markdown("---")
    st.subheader("📊 Раздел 2: Отношение к балльной системе")

    # Вопрос 1: Отношение к системе
    attitude = st.radio(
        "**1. Как вы в целом относитесь к балльно-рейтинговой системе оценивания?**",
        [
            "Положительно - она мотивирует учиться",
            "Нейтрально - безразлично",
            "Скорее негативно - создаёт лишний стресс",
            "Резко отрицательно - система несправедлива",
            "Затрудняюсь ответить"
        ],
        index=1,
        help="Выберите вариант, который наиболее точно отражает ваше мнение"
    )

    # Вопрос 2: Справедливость
    fairness = st.slider(
        "**2. Насколько справедливой вы считаете текущую систему баллов?**",
        min_value=1,
        max_value=10,
        value=5,
        help="1 - полностью несправедлива, 10 - абсолютно справедлива"
    )

    # Вопрос 3: Мотивация
    col1, col2 = st.columns(2)
    with col1:
        motivation = st.slider(
            "**3. Насколько система баллов мотивирует вас учиться?**",
            min_value=1,
            max_value=10,
            value=6,
            help="1 - не мотивирует совсем, 10 - очень сильно мотивирует"
        )

    with col2:
        stress = st.slider(
            "**4. Насколько высок уровень стресса из-за балльной системы?**",
            min_value=1,
            max_value=10,
            value=5,
            help="1 - нет стресса, 10 - очень сильный стресс"
        )

    # Вопрос 5: Плюсы и минусы (мультивыбор)
    st.markdown("**5. Какие недостатки вы видите в балльной системе?** (Выберите все подходящие варианты)")
    disadvantages = st.multiselect(
        "Выберите недостатки:",
        [
            "Слишком большая нагрузка",
            "Не учитывает индивидуальные особенности",
            "Стимулирует зубрежку вместо понимания",
            "Создает конкуренцию между студентами",
            "Слишком сложная система подсчета",
            "Преподаватели необъективны",
            "Нет недостатков - система хорошая",
            "Другое"
        ],
        default=["Стимулирует зубрежку вместо понимания"],
        help="Выберите один или несколько вариантов"
    )

    # Вопрос 6: Предложения по улучшению
    st.markdown("**6. Как можно улучшить систему баллов?**")
    improvement = st.text_area(
        "Ваши предложения:",
        placeholder="Напишите свои идеи по улучшению системы оценивания...",
        height=100,
        help="Ваше мнение очень важно для нас!"
    )

    # Вопрос 7: Альтернативы
    st.markdown("**7. Какую систему оценивания вы предпочитаете?**")
    alternative = st.selectbox(
        "Выберите вариант:",
        [
            "Традиционная 5-балльная система",
            "Текущая балльно-рейтинговая система",
            "100-балльная система",
            "Зачет/незачет",
            "Портфолио достижений",
            "Другое"
        ],
        help="Какая система кажется вам наиболее комфортной"
    )

    # Вопрос 8: Объективность
    objectivity = st.radio(
        "**8. Считаете ли вы, что система баллов объективно оценивает знания?**",
        [
            "Да, полностью",
            "Скорее да",
            "Скорее нет",
            "Нет, необъективна",
            "Затрудняюсь ответить"
        ],
        index=2,
        help="Насколько вы доверяете объективности текущей системы"
    )

    # Вопрос 9: Готовность к изменениям
    st.markdown("**9. Если бы вы могли изменить систему баллов, сделали бы вы это?**")
    change = st.select_slider(
        "Выберите вариант:",
        options=[
            "Категорически против изменений",
            "Мелкие изменения",
            "Значительные изменения",
            "Полная замена системы",
            "Не знаю"
        ],
        value="Значительные изменения"
    )

    # Вопрос 10: Дополнительный комментарий
    st.markdown("**10. Есть ли у вас другие мысли о балльной системе?**")
    comment = st.text_area(
        "Дополнительные комментарии:",
        placeholder="Напишите всё, что хотите сказать по этой теме...",
        height=80
    )

    st.markdown("---")

    # Кнопка отправки
    submitted = st.form_submit_button(
        "✅ Отправить ответ",
        use_container_width=True,
        type="primary"
    )

    if submitted:
        # Валидация
        if not age:
            st.warning("Пожалуйста, укажите свой возраст!")
        elif not attitude:
            st.warning("Пожалуйста, ответьте на вопрос об отношении к системе!")
        else:
            # Подготовка данных для отправки
            doc_data = {
                "topic": "Отношение к системе баллов",
                "age": int(age),
                "gender": gender,
                "course": course,
                "attitude": attitude,
                "fairness": int(fairness),
                "motivation": int(motivation),
                "stress": int(stress),
                "disadvantages": disadvantages,
                "improvement": improvement,
                "alternative": alternative,
                "objectivity": objectivity,
                "change": change,
                "comment": comment,
                "timestamp": datetime.utcnow()
            }

            # Сохранение в Firebase
            try:
                db.collection("responses_theme_30").add(doc_data)
                st.success("✅ Спасибо! Ваш ответ успешно сохранен!")
                st.balloons()  # 🎈 Визуальный эффект радости

                # Очистка формы (дополнительно)
                st.info("Вы можете заполнить форму снова или посмотреть аналитику ниже")

            except Exception as e:
                st.error(f"❌ Ошибка при сохранении: {e}")

# ============================================
# ПАНЕЛЬ АНАЛИТИКИ
# ============================================
st.markdown("---")

# Более привлекательная кнопка для аналитики
col1, col2, col3 = st.columns([2, 1, 2])
with col2:
    show_analytics = st.checkbox(
        "📊 Показать панель аналитики",
        help="Отобразить результаты опроса в виде графиков и таблиц"
    )

if show_analytics:
    st.markdown("### 📈 Аналитика собранных данных")

    try:
        # Загрузка данных из Firestore
        docs = db.collection("responses_theme_30").stream()
        data = [doc.to_dict() for doc in docs]

        if not data:
            st.warning("😕 Пока нет ни одного ответа. Станьте первым респондентом!")
        else:
            # Создание DataFrame
            df = pd.DataFrame(data)

            # Преобразование timestamp
            if "timestamp" in df.columns:
                df["timestamp"] = pd.to_datetime(df["timestamp"])
                df["date"] = df["timestamp"].dt.date

            # Статистика
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Всего ответов", len(df))
            with col2:
                avg_fairness = df["fairness"].mean()
                st.metric("Средняя справедливость", f"{avg_fairness:.1f}/10")
            with col3:
                avg_motivation = df["motivation"].mean()
                st.metric("Средняя мотивация", f"{avg_motivation:.1f}/10")
            with col4:
                avg_stress = df["stress"].mean()
                st.metric("Средний стресс", f"{avg_stress:.1f}/10")

            st.markdown("---")

            # Вкладки для разных типов графиков
            tab1, tab2, tab3, tab4 = st.tabs([
                "📊 Распределение",
                "📈 Тренды",
                "📋 Данные",
                "📝 Интерпретация"
            ])

            with tab1:
                col1, col2 = st.columns(2)

                with col1:
                    # Отношение к системе
                    fig_attitude = px.pie(
                        df,
                        names="attitude",
                        title="Общее отношение к балльной системе",
                        color_discrete_sequence=px.colors.qualitative.Set3,
                        hole=0.3
                    )
                    fig_attitude.update_traces(textposition='inside', textinfo='percent+label')
                    st.plotly_chart(fig_attitude, use_container_width=True)

                with col2:
                    # Объективность
                    fig_objectivity = px.bar(
                        df["objectivity"].value_counts().reset_index(),
                        x="objectivity",
                        y="count",
                        title="Мнение об объективности системы",
                        color="objectivity",
                        color_discrete_sequence=px.colors.qualitative.Pastel
                    )
                    st.plotly_chart(fig_objectivity, use_container_width=True)

                # Сравнение оценок
                fig_comparison = go.Figure()

                # Добавляем три графика в один
                fig_comparison.add_trace(go.Violin(
                    y=df["fairness"],
                    name="Справедливость",
                    box_visible=True,
                    meanline_visible=True
                ))

                fig_comparison.add_trace(go.Violin(
                    y=df["motivation"],
                    name="Мотивация",
                    box_visible=True,
                    meanline_visible=True
                ))

                fig_comparison.add_trace(go.Violin(
                    y=df["stress"],
                    name="Стресс",
                    box_visible=True,
                    meanline_visible=True
                ))

                fig_comparison.update_layout(
                    title="Сравнение показателей (справедливость vs мотивация vs стресс)",
                    yaxis_title="Оценка (1-10)",
                    showlegend=True
                )
                st.plotly_chart(fig_comparison, use_container_width=True)

                # Недостатки системы (Топ-5)
                st.subheader("📌 Самые частые недостатки системы")
                # Распаковка списка недостатков
                all_disadvantages = []
                for dis in df["disadvantages"]:
                    if isinstance(dis, list):
                        all_disadvantages.extend(dis)
                    else:
                        all_disadvantages.append(dis)

                if all_disadvantages:
                    dis_counts = pd.Series(all_disadvantages).value_counts().head(5)
                    fig_dis = px.bar(
                        x=dis_counts.values,
                        y=dis_counts.index,
                        orientation='h',
                        title="Топ-5 недостатков балльной системы",
                        color=dis_counts.values,
                        color_continuous_scale='Viridis'
                    )
                    fig_dis.update_layout(
                        xaxis_title="Количество упоминаний",
                        yaxis_title="Недостатки"
                    )
                    st.plotly_chart(fig_dis, use_container_width=True)

            with tab2:
                # Возрастное распределение
                col1, col2 = st.columns(2)

                with col1:
                    fig_age = px.histogram(
                        df,
                        x="age",
                        nbins=20,
                        title="Возраст респондентов",
                        color_discrete_sequence=['#FF6B6B']
                    )
                    fig_age.update_layout(
                        xaxis_title="Возраст",
                        yaxis_title="Количество"
                    )
                    st.plotly_chart(fig_age, use_container_width=True)

                with col2:
                    # Распределение по курсам
                    fig_course = px.pie(
                        df,
                        names="course",
                        title="Распределение по курсам",
                        color_discrete_sequence=px.colors.sequential.Blues_r
                    )
                    st.plotly_chart(fig_course, use_container_width=True)

                # Связь курса и справедливости
                fig_course_fairness = px.box(
                    df,
                    x="course",
                    y="fairness",
                    title="Справедливость системы в зависимости от курса",
                    color="course",
                    color_discrete_sequence=px.colors.qualitative.Set2
                )
                st.plotly_chart(fig_course_fairness, use_container_width=True)

                # Heatmap корреляции
                st.subheader("📊 Корреляция между показателями")
                corr_columns = ["fairness", "motivation", "stress"]
                corr_df = df[corr_columns].corr()

                fig_corr = px.imshow(
                    corr_df,
                    text_auto=True,
                    title="Матрица корреляции",
                    color_continuous_scale='RdBu_r',
                    zmin=-1,
                    zmax=1
                )
                st.plotly_chart(fig_corr, use_container_width=True)

            with tab3:
                # Таблица с данными
                st.subheader("📋 Сырые данные")

                # Отображение данных с фильтрацией
                display_cols = ["age", "gender", "course", "attitude", "fairness", "motivation", "stress", "timestamp"]
                display_df = df[display_cols].copy()
                display_df.columns = ["Возраст", "Пол", "Курс", "Отношение", "Справедливость", "Мотивация", "Стресс",
                                      "Время"]

                st.dataframe(
                    display_df,
                    use_container_width=True,
                    height=400,
                    column_config={
                        "Время": st.column_config.DatetimeColumn(
                            "Время ответа",
                            format="DD.MM.YYYY HH:mm"
                        )
                    }
                )

                # Кнопка для скачивания данных
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Скачать данные в CSV",
                    data=csv,
                    file_name=f"survey_results_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            with tab4:
                st.subheader("📝 Интерпретация результатов")

                # Автоматическая генерация интерпретации
                total = len(df)
                pos_attitude = len(df[df["attitude"].str.contains("Положительно")])
                neg_attitude = len(df[df["attitude"].str.contains("Негативно|отрицательно")])

                avg_fairness = df["fairness"].mean()
                avg_motivation = df["motivation"].mean()
                avg_stress = df["stress"].mean()

                st.markdown(f"""
                ### 📊 Ключевые выводы (на основе {total} ответов)

                1. **Общее отношение:**
                   - Положительно относятся: **{pos_attitude / total * 100:.1f}%** респондентов
                   - Негативно относятся: **{neg_attitude / total * 100:.1f}%** респондентов

                2. **Средние оценки:**
                   - Справедливость системы: **{avg_fairness:.1f}/10**
                   - Мотивация к учебе: **{avg_motivation:.1f}/10**
                   - Уровень стресса: **{avg_stress:.1f}/10**

                3. **Основные недостатки (по мнению студентов):**
                """)

                # Вывод топ-3 недостатков
                if all_disadvantages:
                    top3 = pd.Series(all_disadvantages).value_counts().head(3)
                    for idx, (dis, count) in enumerate(top3.items(), 1):
                        st.markdown(f"   - **{idx}. {dis}** ({count} упоминаний)")

                st.markdown("""
                ### 💡 Рекомендации
                - Система баллов нуждается в доработке для снижения уровня стресса
                - Студенты хотят более прозрачной и объективной оценки
                - Необходим баланс между мотивацией и чрезмерной нагрузкой
                """)

    except Exception as e:
        st.error(f"❌ Ошибка при загрузке данных: {e}")
        st.info("Проверьте подключение к Firebase и структуру данных.")

# ============================================
# ПОДВАЛ
# ============================================
st.markdown("---")
st.caption("""
**Методическое пособие 2026** | Учебная практика | Тема №30: Отношение к системе баллов в образовании
""")
st.caption("📧 По вопросам: support@survey.edu")