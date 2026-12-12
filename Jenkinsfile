// Weekly project status pack: test the calculations, then build the report and workbook.
pipeline {
    agent any
    parameters {
        string(name: 'START', defaultValue: '2026-09-08', description: 'Project start date')
        string(name: 'STATUS_DATE', defaultValue: '2026-11-30', description: 'Status date (YYYY-MM-DD)')
        choice(name: 'FAIL_ON', choices: ['none', 'red', 'amber'], description: 'Fail the build at this RAG status')
    }
    triggers { cron('H 15 * * 5') }   // Friday afternoon, ready for Monday's status meeting
    options { timestamps(); timeout(time: 15, unit: 'MINUTES') }
    stages {
        stage('Set up Python') {
            steps { sh 'python3 -m venv .venv && . .venv/bin/activate && pip install -q -r requirements.txt' }
        }
        stage('Test calculations') {
            steps { sh '. .venv/bin/activate && mkdir -p reports && pytest --junitxml=reports/pytest.xml' }
        }
        stage('Build status pack') {
            steps {
                sh ". .venv/bin/activate && python -m pctools.cli --start ${params.START} --status-date ${params.STATUS_DATE} --out reports --fail-on ${params.FAIL_ON}"
            }
        }
    }
    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/pytest.xml'
            archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/**'
        }
    }
}
