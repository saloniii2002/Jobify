import React, { useState, useEffect, useRef } from 'react'
import {
  FileText,
  UploadCloud,
  CheckCircle2,
  AlertCircle,
  AlertTriangle,
  Trash2,
  Check,
  Sparkles,
  Briefcase,
  GraduationCap,
  Code2,
  Layers,
  ArrowRight,
  ExternalLink,
  ShieldCheck,
  Calendar,
  FileCheck,
  Lightbulb,
} from 'lucide-react'
import { resumeAPI } from '../services/api'
import LoadingSpinner from '../components/ui/LoadingSpinner'
import Toast from '../components/ui/Toast'

export default function ResumePage() {
  const [resumes, setResumes] = useState([])
  const [selectedResume, setSelectedResume] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [isDragging, setIsDragging] = useState(false)
  const [toast, setToast] = useState(null)
  const fileInputRef = useRef(null)

  // Fetch all user resumes on mount
  useEffect(() => {
    fetchResumes()
  }, [])

  const fetchResumes = async () => {
    try {
      setIsLoading(true)
      const data = await resumeAPI.list()
      const items = data.items || []
      setResumes(items)

      // Automatically select the active resume or the latest one
      if (items.length > 0) {
        const active = items.find((r) => r.is_active) || items[0]
        setSelectedResume(active)
      } else {
        setSelectedResume(null)
      }
    } catch (err) {
      console.error('Failed to fetch resumes:', err)
      setToast({
        type: 'error',
        message: 'Unable to load resumes. Please check your connection.',
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileSelect = (e) => {
    const file = e.target.files?.[0]
    if (file) {
      handleUpload(file)
    }
  }

  const handleUpload = async (file) => {
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setToast({
        type: 'error',
        message: 'Invalid file format. Please upload a standard PDF (.pdf) file.',
      })
      return
    }

    if (file.size > 10 * 1024 * 1024) {
      setToast({
        type: 'error',
        message: 'File size exceeds 10MB limit.',
      })
      return
    }

    try {
      setIsUploading(true)
      setUploadProgress(20)

      const result = await resumeAPI.upload(file, (progressEvent) => {
        if (progressEvent.total) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          setUploadProgress(Math.min(percent, 85))
        }
      })

      setUploadProgress(100)

      if (result.is_scanned) {
        setToast({
          type: 'warning',
          message: result.message || 'Scanned document detected. OCR is required for selectable text.',
        })
      } else {
        setToast({
          type: 'success',
          message: result.message || 'Resume uploaded and analyzed successfully!',
        })
      }

      await fetchResumes()
    } catch (err) {
      console.error('Upload error:', err)
      const errorDetail = err.response?.data?.detail || 'Failed to process resume. Please try again.'
      setToast({
        type: 'error',
        message: errorDetail,
      })
    } finally {
      setIsUploading(false)
      setUploadProgress(0)
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    }
  }

  const handleDelete = async (resumeId, e) => {
    e.stopPropagation()
    if (!window.confirm('Are you sure you want to delete this resume?')) {
      return
    }

    try {
      await resumeAPI.delete(resumeId)
      setToast({
        type: 'info',
        message: 'Resume deleted successfully.',
      })
      await fetchResumes()
    } catch (err) {
      console.error('Delete error:', err)
      setToast({
        type: 'error',
        message: 'Failed to delete resume.',
      })
    }
  }

  const handleSelectActive = async (resumeId, e) => {
    e.stopPropagation()
    try {
      const updated = await resumeAPI.select(resumeId)
      setToast({
        type: 'success',
        message: `"${updated.file_name}" set as active resume for matching.`,
      })
      await fetchResumes()
    } catch (err) {
      console.error('Select active error:', err)
      setToast({
        type: 'error',
        message: 'Failed to update active resume.',
      })
    }
  }

  // Format file size
  const formatBytes = (bytes) => {
    if (!bytes) return 'N/A'
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
  }

  const extracted = selectedResume?.extracted_data

  return (
    <div className="max-w-6xl mx-auto space-y-8 animate-fade-in pb-12">
      {/* Toast Alert */}
      {toast && (
        <Toast
          type={toast.type}
          message={toast.message}
          onClose={() => setToast(null)}
        />
      )}

      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-3">
            <span>AI Resume Analyzer</span>
            <span className="px-2.5 py-0.5 rounded-full bg-primary-500/20 text-primary-300 text-xs font-semibold border border-primary-500/30">
              PyMuPDF + GenAI
            </span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Upload your resume PDF to extract skills, experience timeline, and receive AI ATS suggestions.
          </p>
        </div>
      </div>

      {/* Hidden File Input */}
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileSelect}
        accept=".pdf"
        className="hidden"
      />

      {/* Upload Drag & Drop Dropzone */}
      <div
        onClick={() => !isUploading && fileInputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault()
          setIsDragging(true)
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={(e) => {
          e.preventDefault()
          setIsDragging(false)
          const file = e.dataTransfer.files?.[0]
          if (file) handleUpload(file)
        }}
        className={`glass-card rounded-2xl p-8 border-2 border-dashed transition-all cursor-pointer text-center group relative overflow-hidden ${
          isDragging
            ? 'border-primary-400 bg-primary-500/10 scale-[1.01]'
            : 'border-white/10 hover:border-primary-500/40 hover:bg-surface-900/50'
        }`}
      >
        <div className="max-w-md mx-auto space-y-3">
          <div className="w-16 h-16 mx-auto rounded-2xl bg-gradient-to-tr from-primary-600/20 to-accent-violet/20 border border-primary-500/30 flex items-center justify-center text-primary-400 group-hover:scale-110 transition-transform shadow-glow-sm">
            {isUploading ? (
              <LoadingSpinner size="md" />
            ) : (
              <UploadCloud className="w-8 h-8" />
            )}
          </div>

          <div>
            <h3 className="text-base font-bold text-white">
              {isUploading ? 'Analyzing Resume...' : 'Drop your resume PDF here, or click to browse'}
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              Supports PDF documents up to 10MB. Text is parsed securely with PyMuPDF.
            </p>
          </div>

          {isUploading && (
            <div className="w-full space-y-2 pt-2 animate-fade-in">
              <div className="w-full bg-surface-900 rounded-full h-2 overflow-hidden border border-white/5">
                <div
                  className="bg-gradient-to-r from-primary-500 to-accent-violet h-full transition-all duration-300 rounded-full"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
              <p className="text-[11px] text-primary-300 font-medium">
                {uploadProgress < 50
                  ? 'Uploading file...'
                  : uploadProgress < 90
                  ? 'Extracting text and identifying technical skills...'
                  : 'Synthesizing structured AI analysis...'}
              </p>
            </div>
          )}

          {!isUploading && (
            <button
              type="button"
              className="px-5 py-2 rounded-xl bg-primary-600 hover:bg-primary-500 text-white text-xs font-semibold shadow-glow-sm transition-all"
            >
              Choose PDF File
            </button>
          )}
        </div>
      </div>

      {/* Main Content Layout: Resumes List + Detailed Analysis */}
      {isLoading ? (
        <div className="py-20 flex justify-center">
          <LoadingSpinner size="lg" label="Loading resume portfolio..." />
        </div>
      ) : resumes.length === 0 ? (
        /* Empty State */
        <div className="glass-card rounded-2xl p-12 text-center border border-white/5 space-y-3">
          <div className="w-14 h-14 mx-auto rounded-2xl bg-surface-900 border border-white/10 flex items-center justify-center text-slate-500">
            <FileText className="w-7 h-7" />
          </div>
          <h3 className="text-base font-bold text-white">No Resumes Uploaded Yet</h3>
          <p className="text-xs text-slate-400 max-w-sm mx-auto">
            Upload your first resume PDF above to unlock personalized job recommendations,
            skill gap roadmaps, and AI mock interview questions.
          </p>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Resumes Portfolio / Version Switcher */}
          <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-white/5">
              <h2 className="text-base font-bold text-white flex items-center gap-2">
                <Layers className="w-4 h-4 text-primary-400" />
                <span>Uploaded Resumes ({resumes.length})</span>
              </h2>
              <span className="text-xs text-slate-400">Click a card to inspect extracted analysis</span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              {resumes.map((r) => {
                const isSelected = selectedResume?.id === r.id
                return (
                  <div
                    key={r.id}
                    onClick={() => setSelectedResume(r)}
                    className={`p-4 rounded-xl border transition-all cursor-pointer flex flex-col justify-between gap-3 ${
                      isSelected
                        ? 'bg-surface-900/90 border-primary-500 shadow-glow-sm'
                        : 'bg-surface-900/40 border-white/5 hover:border-white/20 hover:bg-surface-900/60'
                    }`}
                  >
                    <div className="space-y-1.5">
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex items-center gap-2 overflow-hidden">
                          <FileText
                            className={`w-4 h-4 flex-shrink-0 ${
                              isSelected ? 'text-primary-400' : 'text-slate-400'
                            }`}
                          />
                          <h4 className="text-xs font-bold text-white truncate" title={r.file_name}>
                            {r.file_name}
                          </h4>
                        </div>
                        {r.is_active && (
                          <span className="px-2 py-0.5 rounded-full bg-emerald-950/80 text-emerald-400 text-[10px] font-semibold border border-emerald-500/30 flex-shrink-0">
                            Active
                          </span>
                        )}
                      </div>

                      <div className="flex items-center gap-3 text-[11px] text-slate-400">
                        <span>{formatBytes(r.file_size_bytes)}</span>
                        <span>•</span>
                        <span>{new Date(r.uploaded_at).toLocaleDateString()}</span>
                      </div>
                    </div>

                    <div className="flex items-center justify-between pt-2 border-t border-white/5 text-xs">
                      {!r.is_active ? (
                        <button
                          onClick={(e) => handleSelectActive(r.id, e)}
                          className="text-[11px] text-primary-400 hover:text-primary-300 font-medium transition-colors"
                        >
                          Set Active
                        </button>
                      ) : (
                        <span className="text-[11px] text-slate-400 flex items-center gap-1">
                          <Check className="w-3 h-3 text-emerald-400" /> Selected for Matching
                        </span>
                      )}

                      <button
                        onClick={(e) => handleDelete(r.id, e)}
                        className="text-slate-500 hover:text-rose-400 p-1 rounded transition-colors"
                        title="Delete resume"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>

          {/* Selected Resume Extracted Details */}
          {selectedResume && (
            <div className="space-y-6">
              {/* Overview & Candidate Summary Card */}
              <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-white/5">
                  <div>
                    <span className="text-[10px] uppercase font-bold tracking-wider text-primary-400">
                      Extracted Resume Profile
                    </span>
                    <h2 className="text-xl font-bold text-white mt-0.5">
                      {selectedResume.file_name}
                    </h2>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs px-2.5 py-1 rounded-lg bg-surface-900 border border-white/10 text-slate-300">
                      Model: {extracted?.extraction_model || 'PyMuPDF'}
                    </span>
                    <span
                      className={`text-xs px-2.5 py-1 rounded-lg font-semibold border ${
                        selectedResume.parse_status === 'success'
                          ? 'bg-emerald-950/60 text-emerald-400 border-emerald-500/30'
                          : 'bg-amber-950/60 text-amber-400 border-amber-500/30'
                      }`}
                    >
                      {selectedResume.parse_status === 'success' ? 'Fully Parsed' : 'Scanned / Partial'}
                    </span>
                  </div>
                </div>

                {extracted?.candidate_summary && (
                  <div>
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
                      Professional Summary
                    </h3>
                    <p className="text-sm text-slate-200 leading-relaxed bg-surface-900/50 p-4 rounded-xl border border-white/5">
                      {extracted.candidate_summary}
                    </p>
                  </div>
                )}
              </div>

              {/* Technical & Soft Skills Visualizer */}
              <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-base font-bold text-white flex items-center gap-2">
                    <Code2 className="w-4 h-4 text-accent-cyan" />
                    <span>Technical & Domain Skills</span>
                  </h3>
                  <span className="text-xs px-2 py-0.5 rounded-full bg-accent-cyan/10 text-accent-cyan font-bold border border-accent-cyan/20">
                    {extracted?.technical_skills?.length || 0} Skills Detected
                  </span>
                </div>

                {extracted?.technical_skills && extracted.technical_skills.length > 0 ? (
                  <div className="flex flex-wrap gap-2 pt-1">
                    {extracted.technical_skills.map((skill, idx) => (
                      <span
                        key={idx}
                        className="px-3 py-1.5 rounded-xl bg-surface-900/90 border border-white/10 text-xs font-medium text-slate-200 hover:border-accent-cyan/40 hover:text-white transition-all shadow-sm"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 italic">No specific technical skills extracted.</p>
                )}

                {/* Soft Skills */}
                {extracted?.soft_skills && extracted.soft_skills.length > 0 && (
                  <div className="pt-3 border-t border-white/5">
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                      Soft & Operational Skills
                    </h4>
                    <div className="flex flex-wrap gap-2">
                      {extracted.soft_skills.map((skill, idx) => (
                        <span
                          key={idx}
                          className="px-2.5 py-1 rounded-lg bg-surface-900/60 border border-white/5 text-xs text-slate-300"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Experience and Education Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Experience Timeline */}
                <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
                  <h3 className="text-base font-bold text-white flex items-center gap-2">
                    <Briefcase className="w-4 h-4 text-primary-400" />
                    <span>Work Experience & Roles</span>
                  </h3>

                  {extracted?.experience && Array.isArray(extracted.experience) && extracted.experience.length > 0 ? (
                    <div className="space-y-3">
                      {extracted.experience.map((exp, idx) => (
                        <div
                          key={idx}
                          className="p-3.5 rounded-xl bg-surface-900/60 border border-white/5 space-y-1.5"
                        >
                          <div className="flex items-start justify-between gap-2">
                            <h4 className="text-xs font-bold text-white">{exp.title || 'Engineer'}</h4>
                            <span className="text-[10px] text-slate-400 flex items-center gap-1">
                              <Calendar className="w-3 h-3" />
                              {exp.start_date || '2022'} - {exp.end_date || 'Present'}
                            </span>
                          </div>
                          <p className="text-xs text-primary-300 font-medium">{exp.company}</p>
                          {exp.description && (
                            <p className="text-xs text-slate-400 leading-relaxed">{exp.description}</p>
                          )}
                          {exp.highlights && Array.isArray(exp.highlights) && exp.highlights.length > 0 && (
                            <ul className="list-disc list-inside text-[11px] text-slate-400 space-y-0.5 pt-1">
                              {exp.highlights.slice(0, 3).map((hl, hli) => (
                                <li key={hli}>{hl}</li>
                              ))}
                            </ul>
                          )}
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-slate-500 italic">No formal experience entries detected.</p>
                  )}
                </div>

                {/* Education */}
                <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
                  <h3 className="text-base font-bold text-white flex items-center gap-2">
                    <GraduationCap className="w-4 h-4 text-accent-emerald" />
                    <span>Education & Academics</span>
                  </h3>

                  {extracted?.education && Array.isArray(extracted.education) && extracted.education.length > 0 ? (
                    <div className="space-y-3">
                      {extracted.education.map((edu, idx) => (
                        <div
                          key={idx}
                          className="p-3.5 rounded-xl bg-surface-900/60 border border-white/5 space-y-1"
                        >
                          <h4 className="text-xs font-bold text-white">
                            {edu.degree || "Bachelor's Degree"} {edu.field_of_study ? `in ${edu.field_of_study}` : ''}
                          </h4>
                          <p className="text-xs text-accent-emerald font-medium">{edu.institution}</p>
                          {edu.grade_or_gpa && (
                            <p className="text-[11px] text-slate-400">Score / GPA: {edu.grade_or_gpa}</p>
                          )}
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-slate-500 italic">No formal education entries detected.</p>
                  )}
                </div>
              </div>

              {/* Projects & Certifications Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Projects */}
                <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
                  <h3 className="text-base font-bold text-white flex items-center gap-2">
                    <Layers className="w-4 h-4 text-accent-violet" />
                    <span>Key Projects</span>
                  </h3>

                  {extracted?.projects && Array.isArray(extracted.projects) && extracted.projects.length > 0 ? (
                    <div className="space-y-3">
                      {extracted.projects.map((proj, idx) => (
                        <div
                          key={idx}
                          className="p-3.5 rounded-xl bg-surface-900/60 border border-white/5 space-y-1.5"
                        >
                          <div className="flex items-center justify-between">
                            <h4 className="text-xs font-bold text-white">{proj.name}</h4>
                            {proj.link && (
                              <a
                                href={proj.link}
                                target="_blank"
                                rel="noreferrer"
                                className="text-slate-400 hover:text-white"
                              >
                                <ExternalLink className="w-3.5 h-3.5" />
                              </a>
                            )}
                          </div>
                          <p className="text-xs text-slate-400 leading-relaxed">{proj.description}</p>
                          {proj.technologies && Array.isArray(proj.technologies) && proj.technologies.length > 0 && (
                            <div className="flex flex-wrap gap-1 pt-1">
                              {proj.technologies.map((t, ti) => (
                                <span
                                  key={ti}
                                  className="text-[10px] px-2 py-0.5 rounded bg-surface-800 text-slate-300"
                                >
                                  {t}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-slate-500 italic">No project entries extracted.</p>
                  )}
                </div>

                {/* Certifications */}
                <div className="glass-card rounded-2xl p-6 border border-white/5 space-y-4">
                  <h3 className="text-base font-bold text-white flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-accent-amber" />
                    <span>Certifications & Accreditations</span>
                  </h3>

                  {extracted?.certifications && Array.isArray(extracted.certifications) && extracted.certifications.length > 0 ? (
                    <div className="space-y-2">
                      {extracted.certifications.map((cert, idx) => (
                        <div
                          key={idx}
                          className="p-3 rounded-xl bg-surface-900/60 border border-white/5 flex items-center gap-2.5 text-xs text-slate-300"
                        >
                          <CheckCircle2 className="w-4 h-4 text-accent-amber flex-shrink-0" />
                          <span>{typeof cert === 'string' ? cert : cert.name || JSON.stringify(cert)}</span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-slate-500 italic">No certifications listed.</p>
                  )}
                </div>
              </div>

              {/* ATS Improvement Recommendations */}
              {extracted?.improvement_suggestions && extracted.improvement_suggestions.length > 0 && (
                <div className="glass-card rounded-2xl p-6 border border-primary-500/20 bg-gradient-to-r from-primary-950/40 via-surface-900/60 to-surface-950 space-y-3 shadow-glass">
                  <h3 className="text-base font-bold text-white flex items-center gap-2">
                    <Lightbulb className="w-4 h-4 text-accent-amber" />
                    <span>AI ATS Optimization Recommendations</span>
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                    {extracted.improvement_suggestions.map((suggestion, idx) => (
                      <div
                        key={idx}
                        className="p-3.5 rounded-xl bg-surface-900/80 border border-white/5 flex items-start gap-2.5 text-xs text-slate-300"
                      >
                        <Sparkles className="w-4 h-4 text-primary-400 flex-shrink-0 mt-0.5" />
                        <span>{suggestion}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
