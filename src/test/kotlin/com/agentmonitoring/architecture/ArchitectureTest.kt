package com.agentmonitoring.architecture

import com.agentmonitoring.bootstrap.AiWorkflowMonitorApplication
import com.tngtech.archunit.core.domain.JavaClass
import com.tngtech.archunit.core.domain.JavaClass.Predicates.resideInAnyPackage
import com.tngtech.archunit.core.domain.JavaClasses
import com.tngtech.archunit.core.domain.properties.HasName.Predicates.nameMatching
import com.tngtech.archunit.core.importer.Location
import com.tngtech.archunit.junit.AnalyzeClasses
import com.tngtech.archunit.junit.ArchTest
import com.tngtech.archunit.junit.LocationProvider
import com.tngtech.archunit.lang.conditions.ArchConditions.dependOnClassesThat
import com.tngtech.archunit.lang.conditions.ArchConditions.not
import com.tngtech.archunit.lang.conditions.ArchConditions.resideOutsideOfPackage
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes
import com.tngtech.archunit.library.dependencies.SliceAssignment
import com.tngtech.archunit.library.dependencies.SliceIdentifier
import com.tngtech.archunit.library.dependencies.SlicesRuleDefinition.slices
import java.io.File

class MainClasses : LocationProvider {
    override fun get(testClass: Class<*>): Set<Location> =
        System.getProperty("architecture.mainClasses").split(File.pathSeparator)
            .map(::File)
            .filter { it.isDirectory }
            .map { Location.of(it.toPath()) }
            .toSet()
}

@AnalyzeClasses(locations = [MainClasses::class])
class ArchitectureTest {
    @ArchTest
    fun productionClassesArePresent(imported: JavaClasses) {
        check(imported.contain(AiWorkflowMonitorApplication::class.java)) { "Missing production application classes" }
    }

    @ArchTest
    fun productionUsesTargetNamespace(imported: JavaClasses) {
        classes().should().resideInAPackage("com.agentmonitoring..").check(imported)
    }

    @ArchTest
    fun applicationDependsInward(imported: JavaClasses) {
        val outward = resideInAnyPackage("..infrastructure..", "..bootstrap..")
        classes().should(resideOutsideOfPackage("..application..").or(not(dependOnClassesThat(outward))))
            .check(imported)
    }

    @ArchTest
    fun domainIsIndependentOfInfrastructure(imported: JavaClasses) {
        val infrastructure = resideInAnyPackage(
            "org.springframework..", "reactor..", "org.reactivestreams..", "io.r2dbc..",
            "com.fasterxml.jackson..", "tools.jackson..", "org.postgresql..", "org.flywaydb..",
            "java.nio.file..", "kotlin.io.path..", "java.net.http..", "io.netty..", "io.ktor..",
            "org.apache.http..", "org.apache.hc..", "okhttp3..", "io.cloudevents..", "org.eclipse.jgit..",
            "..adapter..", "..adapters..", "..infrastructure..", "..application..", "..bootstrap..", "..codex..",
        ).or(nameMatching("""java\.io\.(File.*|RandomAccessFile)|kotlin\.io\.FilesKt.*"""))
            .or(nameMatching("""java\.nio\.channels\.(AsynchronousFileChannel|FileChannel.*|FileLock.*)"""))
            .or(nameMatching("""java\.net\.(HttpURLConnection|URLConnection)|javax\.net\.ssl\.HttpsURLConnection"""))

        // Check the whole production set even when only the composition root exists.
        classes().should(resideOutsideOfPackage("..domain..").or(not(dependOnClassesThat(infrastructure))))
            .check(imported)
    }

    @ArchTest
    fun packagesHaveNoCycles(imported: JavaClasses) {
        slices().assignedFrom(object : SliceAssignment {
            override fun getIdentifierOf(javaClass: JavaClass): SliceIdentifier =
                SliceIdentifier.of(javaClass.packageName)

            override fun getDescription(): String = "each production package"
        }).should().beFreeOfCycles().check(imported)
    }
}
