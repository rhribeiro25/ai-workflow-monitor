package com.agentmonitoring.bootstrap

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication

@SpringBootApplication(scanBasePackages = ["com.agentmonitoring"])
class AiWorkflowMonitorApplication

fun main(args: Array<String>) {
	runApplication<AiWorkflowMonitorApplication>(*args)
}
