class PerformanceEvaluator:
    @staticmethod
    def calculate_metrics(flagged_nodes: set[str], ground_truth_sybils: set[str], all_nodes: set[str]) -> dict:
        """
        Evaluates True Positive Rate (TPR) and False Positive Rate (FPR).
        """
        actual_sybils = ground_truth_sybils
        actual_honest = all_nodes - ground_truth_sybils
        
        # True Positives: Real Sybils that were correctly flagged
        tp = len(flagged_nodes.intersection(actual_sybils))
        
        # False Positives: Innocent nodes that were wrongly flagged
        fp = len(flagged_nodes.intersection(actual_honest))
        
        fn = len(actual_sybils - flagged_nodes)
        tn = len(actual_honest - flagged_nodes)
        
        tpr = (tp / len(actual_sybils) * 100.0) if actual_sybils else 100.0
        fpr = (fp / len(actual_honest) * 100.0) if actual_honest else 0.0
        
        return {
            "TPR": round(tpr, 2),
            "FPR": round(fpr, 2),
            "TP": tp,
            "FP": fp,
            "TN": tn,
            "FN": fn
        }