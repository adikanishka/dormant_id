"""
Dormant ID Detection Workflow
Dormancy detection logic for IBM IDs.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('dormant_workflow.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class DormantIDWorkflow:
    """
    Complete workflow for detecting dormant IBM IDs.
    
    Steps:
    1. Load IBM IDs from source
    2. Dormancy Detection - Check last login dates
    3. Generate reports and alerts
    """
    
    def __init__(self):
        """
        Initialize the workflow.
        """
        self.workflow_stats = {
            'total_ids': 0,
            'dormant_4year': 0,
            'dormant_5year': 0,
            'active_ids': 0
        }
        logger.info("DormantIDWorkflow initialized")
    
    def load_ids_from_file(self, filename: str) -> List[str]:
        """
        Load IBM IDs from a JSON file.
        
        Args:
            filename: Path to JSON file containing IBM ID records
        
        Returns:
            List of IBM IDs
        """
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            ids = [record['id'] for record in data if 'id' in record]
            logger.info(f"Loaded {len(ids)} IBM IDs from {filename}")
            return ids
        
        except FileNotFoundError:
            logger.error(f"File not found: {filename}")
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error loading file: {e}")
            return []
    
    def step1_load_data(self, source: str) -> List[Dict]:
        """
        Step 1: Load IBM ID records from data source.
        
        Args:
            source: Path to data source file
        
        Returns:
            List of IBM ID records
        """
        logger.info("=" * 60)
        logger.info("STEP 1: Loading IBM IDs from source")
        logger.info("=" * 60)
        
        try:
            with open(source, 'r') as f:
                data = json.load(f)
            
            self.workflow_stats['total_ids'] = len(data)
            logger.info(f"✓ Loaded {len(data)} IBM ID records")
            return data
        
        except FileNotFoundError:
            logger.error(f"File not found: {source}")
            return []
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error loading file: {e}")
            return []
    
    def step2_detect_dormancy(self, records: List[Dict]) -> Dict:
        """
        Step 2: Dormancy Detection.
        
        Analyzes last login dates to identify dormant accounts:
        - 4-year dormant: Last login 3.5-4.5 years ago
        - 5-year dormant: Last login 4.5+ years ago
        
        Args:
            records: List of IBM ID records
        
        Returns:
            Dormancy analysis results
        """
        logger.info("=" * 60)
        logger.info("STEP 2: Dormancy Detection")
        logger.info("=" * 60)
        
        today = datetime.now()
        dormant_4year = []
        dormant_5year = []
        active = []
        
        for record in records:
            ibm_id = record.get('id', 'unknown')
            
            # Parse last login date
            try:
                last_login_str = record.get('last_login', '')
                last_login = datetime.strptime(last_login_str, "%Y-%m-%d")
                days_since_login = (today - last_login).days
                years_since_login = days_since_login / 365.25
                
                # Classify based on dormancy period
                if years_since_login >= 4.5:
                    # 5-year dormant (4.5+ years)
                    dormant_5year.append({
                        'id': ibm_id,
                        'last_login': last_login_str,
                        'days_dormant': days_since_login,
                        'years_dormant': round(years_since_login, 2),
                        'status': record.get('status', 'unknown')
                    })
                elif years_since_login >= 3.5:
                    # 4-year dormant (3.5-4.5 years)
                    dormant_4year.append({
                        'id': ibm_id,
                        'last_login': last_login_str,
                        'days_dormant': days_since_login,
                        'years_dormant': round(years_since_login, 2),
                        'status': record.get('status', 'unknown')
                    })
                else:
                    # Active (less than 3.5 years)
                    active.append({
                        'id': ibm_id,
                        'last_login': last_login_str,
                        'days_since_login': days_since_login,
                        'status': record.get('status', 'unknown')
                    })
            
            except (ValueError, KeyError) as e:
                logger.warning(f"Error processing {ibm_id}: {e}")
                continue
        
        self.workflow_stats['dormant_4year'] = len(dormant_4year)
        self.workflow_stats['dormant_5year'] = len(dormant_5year)
        self.workflow_stats['active_ids'] = len(active)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'total_analyzed': len(records),
            'dormant_4year_count': len(dormant_4year),
            'dormant_5year_count': len(dormant_5year),
            'active_count': len(active),
            'dormant_4year': dormant_4year,
            'dormant_5year': dormant_5year,
            'active': active
        }
        
        logger.info(f"✓ Dormancy analysis complete:")
        logger.info(f"  - 5-year dormant: {len(dormant_5year)}")
        logger.info(f"  - 4-year dormant: {len(dormant_4year)}")
        logger.info(f"  - Active: {len(active)}")
        
        return results
    
    def step3_generate_report(self, dormancy_results: Dict) -> Dict:
        """
        Step 3: Generate comprehensive report.
        
        Args:
            dormancy_results: Results from dormancy detection
        
        Returns:
            Complete workflow report
        """
        logger.info("=" * 60)
        logger.info("STEP 3: Generating Report")
        logger.info("=" * 60)
        
        report = {
            'workflow_timestamp': datetime.now().isoformat(),
            'summary': self.workflow_stats,
            'dormancy_details': {
                'total_analyzed': dormancy_results['total_analyzed'],
                'dormant_5year_count': dormancy_results['dormant_5year_count'],
                'dormant_4year_count': dormancy_results['dormant_4year_count'],
                'active_count': dormancy_results['active_count']
            },
            'alerts': {
                'high_priority_dormant': dormancy_results['dormant_5year'][:10]  # Top 10
            }
        }
        
        # Save report to file
        report_filename = f"dormant_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"✓ Report generated: {report_filename}")
        return report
    
    def run_complete_workflow(self, source_file: str) -> Dict:
        """
        Execute the complete dormant ID detection workflow.
        
        Args:
            source_file: Path to source data file
        
        Returns:
            Complete workflow results
        """
        logger.info("\n" + "=" * 60)
        logger.info("DORMANT ID DETECTION WORKFLOW - STARTING")
        logger.info("=" * 60 + "\n")
        
        try:
            # Step 1: Load data
            records = self.step1_load_data(source_file)
            if not records:
                logger.error("No IBM ID records loaded. Workflow aborted.")
                return {}
            
            # Step 2: Detect dormancy
            dormancy_results = self.step2_detect_dormancy(records)
            
            # Step 3: Generate report
            report = self.step3_generate_report(dormancy_results)
            
            logger.info("\n" + "=" * 60)
            logger.info("WORKFLOW COMPLETED SUCCESSFULLY")
            logger.info("=" * 60)
            logger.info(f"Total IDs processed: {self.workflow_stats['total_ids']}")
            logger.info(f"5-year dormant: {self.workflow_stats['dormant_5year']}")
            logger.info(f"4-year dormant: {self.workflow_stats['dormant_4year']}")
            logger.info(f"Active: {self.workflow_stats['active_ids']}")
            logger.info("=" * 60 + "\n")
            
            return report
        
        except Exception as e:
            logger.error(f"Workflow failed: {e}")
            import traceback
            traceback.print_exc()
            return {}


def main():
    """
    Main function to run the dormant ID detection workflow.
    """
    print("\n" + "=" * 60)
    print("DORMANT ID DETECTION WORKFLOW")
    print("=" * 60 + "\n")
    
    # Initialize workflow
    workflow = DormantIDWorkflow()
    
    # Run complete workflow
    source_file = "ibm_ids_test_dataset.json"
    report = workflow.run_complete_workflow(source_file)
    
    if report:
        print("\n✓ Workflow completed successfully!")
        print(f"✓ Check 'dormant_workflow.log' for detailed logs")
        print(f"✓ Report saved with timestamp")
    else:
        print("\n✗ Workflow failed. Check logs for details.")


if __name__ == "__main__":
    main()

# Made with Bob