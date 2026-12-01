"""Chạy E1 trên dataset dùng chung, chỉ ghi kết quả vào results/e1."""
import pandas as pd
import matplotlib.pyplot as plt
from e1_core import (load_dataset, load_image, evaluate, select_control_dev,
                     ALPHAS, add_shadow, save_results, OUT, plot_case)


def main():
    dev, test = load_dataset()
    results = []
    for row in test.itertuples(index=False):
        results.extend(evaluate(row, load_image(row)))
    comparison = pd.DataFrame(results)
    rows = []
    for row in select_control_dev(dev).itertuples(index=False):
        image = load_image(row)
        for alpha in ALPHAS:
            result = evaluate(row, add_shadow(image, alpha), ['baseline'])[0]
            rows.append({**result, 'alpha': alpha})
    control = pd.DataFrame(rows)
    summary, comp, ctrl = save_results(comparison, control, test)
    case_dir = OUT / "failure_cases"
    case_dir.mkdir(exist_ok=True)
    for name in ["kaggle_test_car_8.jpg", "kaggle_test_car_570.jpg", "kaggle_test_car_84.jpg"]:
        row = next(test[test.filename == name].itertuples(index=False))
        pred = comparison.loc[(comparison.filename == name) & (comparison.method == "baseline"), "prediction"].iloc[0]
        fig = plot_case(row, pred)
        fig.savefig(case_dir / name.replace(".jpg", ".png"), dpi=120)
        plt.close(fig)
    print(summary.to_string(index=False))
    print(comp.to_string(index=False))
    print(ctrl.to_string(index=False))


if __name__ == '__main__':
    main()
