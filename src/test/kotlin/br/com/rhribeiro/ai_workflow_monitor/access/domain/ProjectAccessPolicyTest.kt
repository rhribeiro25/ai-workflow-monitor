package br.com.rhribeiro.ai_workflow_monitor.access.domain

import org.junit.jupiter.api.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class ProjectAccessPolicyTest {
    private val owner = PrincipalId("owner")
    private val project = ProjectId("project-a")
    private val ownerGrant = ProjectGrant(owner, project, ProjectRole.OWNER, revoked = false)
    private val producer = PrincipalId("codex")
    private val producerGrant = ProjectGrant(producer, project, ProjectRole.PRODUCER, revoked = false)

    @Test
    fun `owner can read history in the granted project`() {
        assertTrue(ProjectAccessPolicy.allows(owner, project, ProjectAction.READ_HISTORY, ownerGrant))
    }

    @Test
    fun `owner permissions exclude submission, raw content and orchestration`() {
        assertEquals(
            setOf(
                ProjectAction.REGISTER_PROJECT,
                ProjectAction.MANAGE_PRODUCER_GRANTS,
                ProjectAction.READ_HISTORY,
                ProjectAction.SUBSCRIBE,
                ProjectAction.REPLAY,
                ProjectAction.READ_EVIDENCE,
                ProjectAction.EXPORT,
                ProjectAction.DELETE_HISTORY,
            ),
            permissions(owner, project, ownerGrant),
        )
    }

    @Test
    fun `producer may only submit events`() {
        assertEquals(setOf(ProjectAction.SUBMIT_EVENT), permissions(producer, project, producerGrant))
    }

    @Test
    fun `a grant from another project gives no permissions`() {
        val other = ProjectId("project-b")
        for (grant in listOf(ownerGrant, producerGrant)) {
            assertTrue(permissions(grant.principal, other, grant).isEmpty())
        }
    }

    @Test
    fun `a principal cannot reuse another principal's grant`() {
        assertTrue(permissions(producer, project, ownerGrant).isEmpty())
        assertTrue(permissions(owner, project, producerGrant).isEmpty())
    }

    @Test
    fun `anonymous and ungranted principals cannot act`() {
        assertTrue(permissions(null, project, ownerGrant).isEmpty())
        assertTrue(permissions(owner, project, null).isEmpty())
    }

    @Test
    fun `matching blank identities still deny access`() {
        val blankPrincipal = PrincipalId(" ")
        val blankProject = ProjectId("")
        assertTrue(permissions(blankPrincipal, project, ownerGrant.copy(principal = blankPrincipal)).isEmpty())
        assertTrue(permissions(owner, blankProject, ownerGrant.copy(project = blankProject)).isEmpty())
    }

    @Test
    fun `revocation removes every permission for both roles`() {
        for (grant in listOf(ownerGrant, producerGrant)) {
            assertTrue(permissions(grant.principal, project, grant).isNotEmpty())
            assertTrue(permissions(grant.principal, project, grant.copy(revoked = true)).isEmpty())
        }
    }

    @Test
    fun `a prior subscription does not authorize delivery or replay after revocation`() {
        assertTrue(ProjectAccessPolicy.allows(owner, project, ProjectAction.SUBSCRIBE, ownerGrant))
        val revoked = ownerGrant.copy(revoked = true)
        assertFalse(ProjectAccessPolicy.allows(owner, project, ProjectAction.SUBSCRIBE, revoked))
        assertFalse(ProjectAccessPolicy.allows(owner, project, ProjectAction.REPLAY, revoked))
    }

    private fun permissions(principal: PrincipalId?, target: ProjectId, grant: ProjectGrant?) =
        ProjectAction.entries.filterTo(mutableSetOf()) { action ->
            ProjectAccessPolicy.allows(principal, target, action, grant)
        }
}
