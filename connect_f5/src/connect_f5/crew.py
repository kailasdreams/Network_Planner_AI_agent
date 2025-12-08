from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from connect_f5.tools.f5_tools import (
    CreateF5Node,
    CreateF5Pool,
    CreateF5Monitor,
    ConfigureF5SSL,
    CreateF5VirtualServer,
    VerifyF5Routing,
    TestF5VIP,
    CheckF5PoolHealth,
    GetF5Logs
)
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

@CrewBase
class ConnectF5():
    """ConnectF5 crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools
    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'], # type: ignore[index]
            verbose=True
        )

    @agent
    def reporting_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['reporting_analyst'], # type: ignore[index]
            verbose=True
        )

    @agent
    def load_balancer_operations_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config['load_balancer_operations_engineer'], # type: ignore[index]
            verbose=True
        )

    @agent
    def f5_operation_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config['F5_operation_engineer'], # type: ignore[index]
            verbose=True,
            tools=[
                CreateF5Node(),
                CreateF5Pool(),
                CreateF5Monitor(),
                ConfigureF5SSL(),
                CreateF5VirtualServer(),
                VerifyF5Routing(),
                TestF5VIP(),
                CheckF5PoolHealth(),
                GetF5Logs()
            ]
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'], # type: ignore[index]
        )

    @task
    def reporting_task(self) -> Task:
        return Task(
            config=self.tasks_config['reporting_task'], # type: ignore[index]
            output_file='report.md'
        )

    @task
    def f5_health_monitoring_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_health_monitoring_task'], # type: ignore[index]
            output_file='f5_health_status.md'
        )

    @task
    def f5_configuration_audit_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_configuration_audit_task'], # type: ignore[index]
            output_file='f5_configuration_audit.md'
        )

    @task
    def f5_performance_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_performance_analysis_task'], # type: ignore[index]
            output_file='f5_performance_analysis.md'
        )

    @task
    def f5_incident_response_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_incident_response_task'], # type: ignore[index]
            output_file='f5_incident_response.md'
        )

    @task
    def f5_operational_status_report_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_operational_status_report_task'], # type: ignore[index]
            output_file='f5_operational_status.md'
        )

    @task
    def f5_pre_configuration_check_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_pre_configuration_check_task'], # type: ignore[index]
            output_file='f5_pre_configuration_check.md'
        )

    @task
    def f5_create_nodes_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_create_nodes_task'], # type: ignore[index]
            output_file='f5_nodes_created.md',
            context=[self.f5_pre_configuration_check_task()]
        )

    @task
    def f5_create_pool_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_create_pool_task'], # type: ignore[index]
            output_file='f5_pool_created.md',
            context=[self.f5_create_nodes_task()]
        )

    @task
    def f5_create_monitor_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_create_monitor_task'], # type: ignore[index]
            output_file='f5_monitor_created.md'
        )

    @task
    def f5_configure_ssl_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_configure_ssl_task'], # type: ignore[index]
            output_file='f5_ssl_configured.md'
        )

    @task
    def f5_create_virtual_server_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_create_virtual_server_task'], # type: ignore[index]
            output_file='f5_virtual_server_created.md',
            context=[self.f5_create_pool_task(), self.f5_create_monitor_task(), self.f5_configure_ssl_task()]
        )

    @task
    def f5_post_configuration_validation_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_post_configuration_validation_task'], # type: ignore[index]
            output_file='f5_post_configuration_validation.md',
            context=[self.f5_create_virtual_server_task()]
        )

    @task
    def f5_documentation_task(self) -> Task:
        return Task(
            config=self.tasks_config['f5_documentation_task'], # type: ignore[index]
            output_file='f5_service_documentation.md',
            context=[self.f5_post_configuration_validation_task()]
        )

    @crew
    def crew(self) -> Crew:
        """Creates the ConnectF5 crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )

    def f5_configuration_crew(self) -> Crew:
        """Creates a crew specifically for F5 service configuration workflow"""
        return Crew(
            agents=[self.f5_operation_engineer()],
            tasks=[
                self.f5_pre_configuration_check_task(),
                self.f5_create_nodes_task(),
                self.f5_create_monitor_task(),
                self.f5_create_pool_task(),
                self.f5_configure_ssl_task(),
                self.f5_create_virtual_server_task(),
                self.f5_post_configuration_validation_task(),
                self.f5_documentation_task()
            ],
            process=Process.sequential,
            verbose=True
        )
