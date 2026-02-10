import pandas as pd


def _build_side_result(
    simulation_name: str,
    long_short: str,
    stock_list: pd.Series,
    calendar_data: pd.DataFrame,
    price_change: pd.DataFrame,
    index_change: pd.DataFrame,
    benchmark_col: str = "코스피 200",
    holding_days: int = 30,
) -> pd.DataFrame:
    """Create long-format backtest result rows for one side (LONG/SHORT)."""

    rows = []

    for std_date in stock_list.index:
        # 기준일 다음 영업일부터 holding_days 동안의 수익률을 계산
        std_pos = calendar_data.index[calendar_data["기준일"] == std_date][0]
        price_start_pos = min(std_pos + 1, calendar_data.index.max())
        price_end_pos = min(std_pos + holding_days, calendar_data.index.max())

        price_start_date = calendar_data.loc[price_start_pos, "기준일"]
        price_end_date = calendar_data.loc[price_end_pos, "기준일"]

        stock_codes = stock_list.loc[std_date]

        # 일별 포트 수익률 (동일가중 평균)
        port_ret = price_change.loc[price_start_date:price_end_date, stock_codes].mean(axis=1)
        bm_ret = index_change.loc[price_start_date:price_end_date, benchmark_col]
        excess_ret = port_ret - bm_ret

        # 누적 수익률
        port_cum_ret = (1 + port_ret).cumprod() - 1
        bm_cum_ret = (1 + bm_ret).cumprod() - 1
        excess_cum_ret = port_cum_ret - bm_cum_ret

        for seq, dt in enumerate(port_ret.index, start=1):
            rows.append(
                {
                    "시뮬레이션명": simulation_name,
                    "롱숏구분": long_short,
                    "기준일": std_date,
                    "순번": seq,
                    "포트수익률": port_ret.loc[dt],
                    "BM수익률": bm_ret.loc[dt],
                    "초과수익률": excess_ret.loc[dt],
                    "포트누적수익률": port_cum_ret.loc[dt],
                    "BM누적수익률": bm_cum_ret.loc[dt],
                    "초과누적수익률": excess_cum_ret.loc[dt],
                }
            )

    return pd.DataFrame(rows)


def build_backtest_result_df(
    simulation_name: str,
    long_stock_list: pd.Series,
    short_stock_list: pd.Series,
    calendar_data: pd.DataFrame,
    price_change: pd.DataFrame,
    index_change: pd.DataFrame,
    benchmark_col: str = "코스피 200",
    holding_days: int = 30,
) -> pd.DataFrame:
    """Build a single DataFrame for LONG/SHORT backtest simulation results."""

    long_df = _build_side_result(
        simulation_name=simulation_name,
        long_short="LONG",
        stock_list=long_stock_list,
        calendar_data=calendar_data,
        price_change=price_change,
        index_change=index_change,
        benchmark_col=benchmark_col,
        holding_days=holding_days,
    )

    short_df = _build_side_result(
        simulation_name=simulation_name,
        long_short="SHORT",
        stock_list=short_stock_list,
        calendar_data=calendar_data,
        price_change=price_change,
        index_change=index_change,
        benchmark_col=benchmark_col,
        holding_days=holding_days,
    )

    result_df = pd.concat([long_df, short_df], ignore_index=True)
    return result_df.sort_values(["롱숏구분", "기준일", "순번"]).reset_index(drop=True)


# 사용 예시:
# simul_result_df = build_backtest_result_df(
#     simulation_name="SIMUL_2026Q1",
#     long_stock_list=long_stock_list,
#     short_stock_list=short_stock_list,
#     calendar_data=calendar_data,
#     price_change=price_change,
#     index_change=index_change,
# )
#
# 피벗 예시:
# pivot_df = simul_result_df.pivot_table(
#     index=["시뮬레이션명", "롱숏구분", "기준일", "순번"],
#     values=["포트수익률", "BM수익률", "초과수익률", "포트누적수익률", "BM누적수익률", "초과누적수익률"],
# )
